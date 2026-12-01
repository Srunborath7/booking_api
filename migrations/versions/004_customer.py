"""004_customer: Create customer table."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "004_customer"
down_revision = "003_hotel"


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS customer (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                first_name VARCHAR(100) NOT NULL,
                last_name VARCHAR(100) NOT NULL,
                email VARCHAR(255) NOT NULL UNIQUE,
                phone VARCHAR(20) NOT NULL UNIQUE,
                address VARCHAR(200),
                city VARCHAR(100),
                country VARCHAR(100),
                date_of_birth DATE,
                nationality VARCHAR(100),
                id_number VARCHAR(50),
                is_account BOOLEAN NOT NULL DEFAULT 0,
                auth_account_id INTEGER UNIQUE,
                is_active BOOLEAN NOT NULL DEFAULT 1,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (auth_account_id) REFERENCES auth_accounts (id)
            )
            """
        )
    )
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_customer_uuid ON customer (uuid)"))
    connection.execute(text("CREATE INDEX IF NOT EXISTS ix_customer_email ON customer (email)"))
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_customer_auth_account_id ON customer (auth_account_id)")
    )


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_customer_auth_account_id"))
    connection.execute(text("DROP INDEX IF EXISTS ix_customer_email"))
    connection.execute(text("DROP INDEX IF EXISTS ix_customer_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS customer"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
