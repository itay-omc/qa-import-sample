"""QA sample for the dashboard imports from Render, Railway and Fly.io.

GET /            -> what the app sees: Postgres rows, the Redis counter, QA_SECRET
GET /fill?n=5    -> adds n rows (at most 1000) to table qa_rows, then the page
GET /incr        -> adds one to the Redis key qa:counter, then the page
It runs the same on the old platform and on Deplane, so the page shows
whether the database and the Redis data were copied. A Postgres or Redis
error is shown as its first line. No value is ever printed: QA_SECRET is
"set" or "missing". DATABASE_URL and REDIS_URL are optional.
"""
import os
import socket
import ssl
from http.server import BaseHTTPRequestHandler, HTTPServer
from urllib.parse import parse_qs, unquote, urlparse

import pg8000.native


def pg(fill=0):
    if not os.environ.get("DATABASE_URL"):
        return "postgres: not attached"
    u = urlparse(os.environ["DATABASE_URL"])
    conn = pg8000.native.Connection(user=unquote(u.username or ""), password=unquote(u.password or ""),
                                    host=u.hostname, port=u.port or 5432, database=u.path.lstrip("/"))
    try:
        conn.run("CREATE TABLE IF NOT EXISTS qa_rows (n integer NOT NULL)")
        if fill:
            conn.run("INSERT INTO qa_rows SELECT generate_series(1, :n)", n=fill)
        return "postgres rows: %d" % conn.run("SELECT count(*) FROM qa_rows")[0][0]
    finally:
        conn.close()


def redis(*args):
    u = urlparse(os.environ["REDIS_URL"])
    raw = socket.create_connection((u.hostname, u.port or 6379), timeout=3)
    s = ssl.create_default_context().wrap_socket(raw, server_hostname=u.hostname) if u.scheme == "rediss" else raw
    with s:
        s.settimeout(3)
        f = s.makefile("rwb")

        def call(*parts):
            f.write(b"*%d\r\n" % len(parts))
            for p in parts:
                p = str(p).encode()
                f.write(b"$%d\r\n%s\r\n" % (len(p), p))
            f.flush()
            line = f.readline().rstrip(b"\r\n")
            if line[:1] == b"-":
                raise RuntimeError(line[1:].decode())
            if line[:1] == b"$":
                n = int(line[1:])
                return None if n < 0 else f.read(n + 2)[:-2].decode()
            return line[1:].decode()

        if u.password:
            call("AUTH", unquote(u.username or "default"), unquote(u.password))
        return call(*args)


def kv(incr=False):
    if not os.environ.get("REDIS_URL"):
        return "redis: not attached"
    if incr:
        redis("INCR", "qa:counter")
    return "redis count: %s" % (redis("GET", "qa:counter") or 0)


def line(f, *a):
    try:
        return f(*a)
    except Exception as e:  # noqa: BLE001 - the QA run reads the reason
        return "error: " + (str(e).splitlines() or ["unknown"])[0]


class Handler(BaseHTTPRequestHandler):
    def do_GET(self):
        url = urlparse(self.path)
        n = 0
        if url.path == "/fill":
            try:
                n = max(0, min(int(parse_qs(url.query).get("n", ["5"])[0]), 1000))
            except ValueError:
                n = 5
        lines = ["qa-import-sample",
                 line(pg, n),
                 line(kv, url.path == "/incr"),
                 "QA_SECRET: " + ("set" if os.environ.get("QA_SECRET") else "missing")]
        body = "\n".join(lines) + "\n"
        self.send_response(200)
        self.send_header("Content-Type", "text/plain; charset=utf-8")
        self.end_headers()
        self.wfile.write(body.encode())

    def log_message(self, *args):
        pass


if __name__ == "__main__":
    HTTPServer(("", int(os.environ.get("PORT", "8080"))), Handler).serve_forever()
