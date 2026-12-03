"""007_booking: Create bookings, booking_items, and payments tables."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "007_booking"
down_revision = "006_driver"


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS bookings (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                booking_code VARCHAR(50) NOT NULL UNIQUE,
                customer_id INTEGER NOT NULL,
                hotel_id INTEGER,
                check_in_date DATETIME NOT NULL,
                check_out_date DATETIME NOT NULL,
                guests_count INTEGER NOT NULL DEFAULT 1,
                total_price FLOAT NOT NULL DEFAULT 0.0,
                status VARCHAR(50) NOT NULL DEFAULT 'pending',
                payment_status VARCHAR(50) NOT NULL DEFAULT 'pending',
                notes TEXT,
                cancelled_at DATETIME,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (customer_id) REFERENCES customer (id),
                FOREIGN KEY (hotel_id) REFERENCES hotel (id)
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_bookings_uuid ON bookings (uuid)"))
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_bookings_booking_code ON bookings (booking_code)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_bookings_customer_id ON bookings (customer_id)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_bookings_hotel_id ON bookings (hotel_id)")
    )

    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS booking_items (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                booking_id INTEGER NOT NULL,
                item_type VARCHAR(30) NOT NULL,
                room_id INTEGER,
                vehicle_id INTEGER,
                driver_id INTEGER,
                quantity INTEGER NOT NULL DEFAULT 1,
                unit_price FLOAT NOT NULL DEFAULT 0.0,
                subtotal FLOAT NOT NULL DEFAULT 0.0,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (booking_id) REFERENCES bookings (id) ON DELETE CASCADE,
                FOREIGN KEY (room_id) REFERENCES room (id),
                FOREIGN KEY (vehicle_id) REFERENCES vehicles (id),
                FOREIGN KEY (driver_id) REFERENCES driver (id)
            )
            """
        )
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_booking_items_uuid ON booking_items (uuid)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_booking_items_booking_id ON booking_items (booking_id)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_booking_items_room_id ON booking_items (room_id)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_booking_items_vehicle_id ON booking_items (vehicle_id)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_booking_items_driver_id ON booking_items (driver_id)")
    )

    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS payments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                booking_id INTEGER NOT NULL,
                amount FLOAT NOT NULL,
                payment_method VARCHAR(50) NOT NULL,
                status VARCHAR(50) NOT NULL DEFAULT 'pending',
                transaction_ref VARCHAR(100) UNIQUE,
                paid_at DATETIME,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (booking_id) REFERENCES bookings (id) ON DELETE CASCADE
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_payments_uuid ON payments (uuid)"))
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_payments_booking_id ON payments (booking_id)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_payments_transaction_ref ON payments (transaction_ref)")
    )


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_payments_transaction_ref"))
    connection.execute(text("DROP INDEX IF EXISTS ix_payments_booking_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_payments_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS payments"))

    connection.execute(text("DROP INDEX IF EXISTS ix_booking_items_driver_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_booking_items_vehicle_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_booking_items_room_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_booking_items_booking_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_booking_items_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS booking_items"))

    connection.execute(text("DROP INDEX IF EXISTS ix_bookings_hotel_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_bookings_customer_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_bookings_booking_code"))
    connection.execute(text("DROP INDEX IF EXISTS ix_bookings_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS bookings"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
