"""003_hotel: Create hotel table."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "003_hotel"
down_revision = "002_room_and_room_type"


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS hotel (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL UNIQUE,
                email VARCHAR(255) NOT NULL UNIQUE,
                phone VARCHAR(20) NOT NULL UNIQUE,
                address VARCHAR(200) NOT NULL,
                city VARCHAR(100) NOT NULL,
                country VARCHAR(100) NOT NULL,
                star_rating INTEGER NOT NULL DEFAULT 3,
                description TEXT,
                status BOOLEAN NOT NULL DEFAULT 1,
                always_open BOOLEAN NOT NULL DEFAULT 0,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_hotel_uuid ON hotel (uuid)"))
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_hotel_email ON hotel (email)"))


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_hotel_email"))
    connection.execute(text("DROP INDEX IF EXISTS ix_hotel_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS hotel"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
