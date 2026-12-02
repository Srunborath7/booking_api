"""005_vehicles: Create vehicles table."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "005_vehicles"
down_revision = "004_customer"


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS vehicles (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                name VARCHAR(100) NOT NULL,
                brand VARCHAR(100) NOT NULL,
                model VARCHAR(100) NOT NULL,
                year INTEGER NOT NULL,
                license_plate VARCHAR(50) NOT NULL UNIQUE,
                vehicle_type VARCHAR(50) NOT NULL,
                color VARCHAR(50),
                seats INTEGER NOT NULL DEFAULT 4,
                price_per_day FLOAT NOT NULL DEFAULT 0.0,
                description TEXT,
                is_available BOOLEAN NOT NULL DEFAULT 1,
                is_active BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_vehicles_uuid ON vehicles (uuid)"))
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_vehicles_license_plate ON vehicles (license_plate)")
    )


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_vehicles_license_plate"))
    connection.execute(text("DROP INDEX IF EXISTS ix_vehicles_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS vehicles"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
