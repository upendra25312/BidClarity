from bidclarity.core.settings import Settings
from bidclarity.persistence.database import Database, metadata, worker_ready


def main() -> None:
    settings = Settings()
    if settings.mode != "local_fixture" or settings.database_url:
        raise SystemExit(
            "Reset refused: only the default named local SQLite fixture database is allowed"
        )
    db = Database(settings.db_url())
    if worker_ready(db.engine):
        raise SystemExit("Stop the local stack and wait 15 seconds before resetting synthetic data")
    with db.transaction() as conn:
        for table in reversed(metadata.sorted_tables):
            conn.execute(table.delete())
    print("Reset only .local/bidclarity-fixture.db synthetic records; schema retained")


if __name__ == "__main__":
    main()
