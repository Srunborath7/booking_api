import logging
from typing import Generator

from sqlalchemy import create_engine, event
from sqlalchemy.orm import DeclarativeBase, Session, sessionmaker

from app.core.config import BOOKING_SQL_PATH, settings

logger = logging.getLogger(__name__)

is_sqlite = settings.DATABASE_URL.startswith("sqlite")
connect_args = {"check_same_thread": False} if is_sqlite else {}

engine = create_engine(
    settings.DATABASE_URL,
    echo=False,
    connect_args=connect_args,
)

if is_sqlite:
    @event.listens_for(engine, "connect")
    def _set_sqlite_pragma(dbapi_connection, _connection_record) -> None:
        cursor = dbapi_connection.cursor()
        cursor.execute("PRAGMA foreign_keys=ON")
        cursor.close()

SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


class Base(DeclarativeBase):
    """Base class for SQLAlchemy ORM models."""


def run_booking_sql() -> None:
    """Execute SQL statements from migrations/booking.sql against the database."""
    if not BOOKING_SQL_PATH.exists():
        logger.warning("SQL file not found: %s", BOOKING_SQL_PATH)
        return

    sql_script = BOOKING_SQL_PATH.read_text(encoding="utf-8").strip()
    if not sql_script:
        logger.info("Skipping empty SQL file: %s", BOOKING_SQL_PATH)
        return

    raw_conn = engine.raw_connection()
    try:
        raw_conn.executescript(sql_script)
        raw_conn.commit()
        logger.info("Executed SQL script: %s", BOOKING_SQL_PATH)
    finally:
        raw_conn.close()


def init_db() -> None:
    """Initialize SQLAlchemy tables and apply migrations/booking.sql."""
    import app.domain  # noqa: F401 - register ORM models on Base.metadata

    Base.metadata.create_all(bind=engine)
    run_booking_sql()


def get_db() -> Generator[Session, None, None]:
    """Provide a transactional database session per request."""
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()
