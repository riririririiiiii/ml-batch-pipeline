"""Pure-Python scheduler: runs the batch job every INTERVAL_SECONDS."""
import logging
import signal
import threading
import time

from batch_predict import run_batch
from config import INTERVAL_SECONDS

log = logging.getLogger("scheduler")
stop = threading.Event()


def main() -> None:
    logging.basicConfig(level=logging.INFO,
                        format="%(asctime)s [%(levelname)s] %(message)s")
    signal.signal(signal.SIGINT, lambda *_: stop.set())
    signal.signal(signal.SIGTERM, lambda *_: stop.set())

    log.info("Scheduler started, interval = %s s (Ctrl+C to stop)", INTERVAL_SECONDS)
    while not stop.is_set():
        started = time.monotonic()
        try:
            run_batch()
        except Exception:
            log.exception("Batch run failed, will retry on next tick")
        # sleep the remainder of the interval; wakes up immediately on Ctrl+C
        stop.wait(max(0.0, INTERVAL_SECONDS - (time.monotonic() - started)))
    log.info("Scheduler stopped")


if __name__ == "__main__":
    main()
