import argparse
import signal
import time

from bidclarity.application.jobs import tick
from bidclarity.core.settings import Settings
from bidclarity.persistence.database import Database


def main() -> None:
    parser = argparse.ArgumentParser(description="BidClarity bounded fixture worker")
    parser.add_argument("--once", action="store_true", help="Execute at most one stage")
    args = parser.parse_args()
    settings = Settings()
    db = Database(settings.db_url())
    stopping = False

    def stop(_signal: int, _frame: object) -> None:
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGINT, stop)
    signal.signal(signal.SIGTERM, stop)
    while not stopping:
        worked = tick(db, settings)
        if args.once:
            break
        time.sleep(0.15 if worked else 1)
    db.engine.dispose()


if __name__ == "__main__":
    main()
