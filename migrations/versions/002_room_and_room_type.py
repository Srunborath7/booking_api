"""002_room_and_room_type: Create room_type and room tables."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "002_room_and_room_type"
down_revision = "001_auth_account"


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS room_type (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL UNIQUE,
                description TEXT,
                base_price FLOAT NOT NULL DEFAULT 0.0,
                capacity INTEGER NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_room_type_uuid ON room_type (uuid)")
    )

    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS room (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL UNIQUE,
                floor VARCHAR(100) NOT NULL,
                room_type_id INTEGER NOT NULL,
                is_available BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (room_type_id) REFERENCES room_type (id)
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_room_uuid ON room (uuid)"))
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_room_room_type_id ON room (room_type_id)")
    )


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_room_room_type_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_room_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS room"))
    connection.execute(text("DROP INDEX IF EXISTS ix_room_type_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS room_type"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
