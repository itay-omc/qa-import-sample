# Sample app for the Render, Railway and Fly.io imports

Used by [import-render-dashboard.md](../../import-render-dashboard.md), [import-railway-dashboard.md](../../import-railway-dashboard.md), [import-fly-dashboard.md](../../import-fly-dashboard.md), [import-render-cli.md](../../import-render-cli.md), [import-railway-cli.md](../../import-railway-cli.md) and [import-fly-cli.md](../../import-fly-cli.md). One small Python app (standard library and `pg8000`) that runs the same on the old platform and on Deplane.

| File | What it is |
|---|---|
| `app.py` | The web process. `/` shows `postgres rows: N`, `redis count: N` and `QA_SECRET: set` (never a value). `/fill?n=5` adds 5 rows; `/incr` adds one to the counter. |
| `worker.py` | The worker: prints `qa worker alive` once a minute. |
| `job.py` | The release (pre-deploy) command and the cron job: prints `qa job ran`. |
| `Dockerfile` | Builds all three; the web is its `CMD`. |
| `fly-image.toml` | Fly.io app `qa-fly-web` that runs the public image `nginxinc/nginx-unprivileged:1.27`, with a worker group. |
| `fly-built.toml` | Fly.io app `qa-fly-built` that Fly builds from the `Dockerfile`. |

`DATABASE_URL` and `REDIS_URL` are optional: without them the page says "not attached".

## Publish it once

1. Create an empty repository on GitHub, private is fine, for example `OWNER/qa-import-sample`. Below it is **SAMPLE**.
2. Push this folder as its `main` branch:

```bash
d=$(mktemp -d) && cp -r docs/qa/samples/import-platforms/. "$d" && git -C "$d" init -q -b main && git -C "$d" add -A && git -C "$d" commit -q -m "QA sample: import-platforms" && git -C "$d" push -q git@github.com:OWNER/qa-import-sample.git main
```

3. Give the Deplane GitHub App access to SAMPLE: in the Deplane dashboard, **Connect GitHub**, and on GitHub choose SAMPLE in the app's repository list.
4. Write SAMPLE's name in your evidence note.

Nothing here is secret. `QA_SECRET` and `QA_TOKEN` are set to fake values (`qa-not-a-real-secret`, `qa-not-a-real-token`) on the old platform. Change a file here first, then push again, so the two never drift.
