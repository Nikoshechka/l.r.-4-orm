import os

from sqlalchemy import create_engine, event

# Для лабораторной достаточно локального SQLite.
DATABASE_URL = os.getenv("DATABASE_URL", "sqlite:///protocols.db")

engine = create_engine(DATABASE_URL, echo=False)


@event.listens_for(engine, "connect")
def _enable_sqlite_fk(dbapi_connection, _connection_record) -> None:
    # В SQLite внешние ключи по умолчанию выключены.
    if DATABASE_URL.startswith("sqlite"):
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

