from pathlib import Path
from sqlite3 import Connection as SqliteConnection

from flask import Flask, Response, current_app, g
from sqlalchemy import Engine, create_engine, event, make_url
from sqlalchemy.orm import Session, sessionmaker
from sqlalchemy.pool import ConnectionPoolEntry
from sqlalchemy.schema import CreateIndex, CreateTable

from backend.app.models import Base


def _sqlite_foreign_keys(connection: SqliteConnection, _record: ConnectionPoolEntry) -> None:
    cursor = connection.cursor()
    cursor.execute("PRAGMA foreign_keys=ON")
    cursor.close()


def _engine(url: str) -> Engine:
    parsed = make_url(url)
    if parsed.get_backend_name() == "sqlite":
        if parsed.database and parsed.database != ":memory:":
            Path(parsed.database).parent.mkdir(parents=True, exist_ok=True)
        engine = create_engine(url)
        event.listen(engine, "connect", _sqlite_foreign_keys)
        return engine
    return create_engine(url, pool_pre_ping=True)


def init_app(app: Flask) -> None:
    engine = _engine(str(app.config["DATABASE_URL"]))
    app.extensions["db_engine"] = engine
    app.extensions["db_sessions"] = sessionmaker(engine, expire_on_commit=False)
    app.after_request(_finish)
    app.teardown_appcontext(_close)


def session() -> Session:
    if "db_session" not in g:
        g.db_session = current_app.extensions["db_sessions"]()
    return g.db_session


def create_tables() -> None:
    Base.metadata.create_all(current_app.extensions["db_engine"])


def commit() -> None:
    session().commit()


def _finish(response: Response) -> Response:
    if "db_session" in g:
        if response.status_code < 400:
            g.db_session.commit()
        else:
            g.db_session.rollback()
    return response


def _close(_error: BaseException | None) -> None:
    db_session = g.pop("db_session", None)
    if db_session is not None:
        db_session.close()


def schema_sql() -> str:
    engine = current_app.extensions["db_engine"]
    parts = []
    for table in Base.metadata.sorted_tables:
        parts.append(str(CreateTable(table).compile(dialect=engine.dialect)).strip() + ";")
        for index in sorted(table.indexes, key=lambda found: str(found.name)):
            parts.append(str(CreateIndex(index).compile(dialect=engine.dialect)).strip() + ";")
    return "\n\n".join(parts) + "\n"
