"""QA sample worker: prints one line a minute, so its logs show it runs."""
import time

while True:
    print("qa worker alive", flush=True)
    time.sleep(60)
