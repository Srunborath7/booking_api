"""006_driver: Create driver table."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "006_driver"
down_revision = "005_vehicles"


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS driver (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL UNIQUE,
                age INTEGER DEFAULT 18,
                phone VARCHAR(12),
                address VARCHAR(255) NOT NULL,
                license_number VARCHAR(50) NOT NULL UNIQUE,
                status BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_driver_uuid ON driver (uuid)"))


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_driver_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS driver"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
