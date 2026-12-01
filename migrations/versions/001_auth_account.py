"""001_auth_account: Create auth_accounts table."""

from sqlalchemy import text
from sqlalchemy.engine import Connection

from app.core.database import engine

revision = "001_auth_account"
down_revision = None


def upgrade(connection: Connection) -> None:
    connection.execute(
        text(
            """
            CREATE TABLE IF NOT EXISTS auth_accounts (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                uuid VARCHAR(36) NOT NULL UNIQUE,
                username VARCHAR(255) NOT NULL UNIQUE,
                email VARCHAR(255) NOT NULL UNIQUE,
                password VARCHAR(255) NOT NULL,
                created_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
                updated_at DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_auth_accounts_uuid ON auth_accounts (uuid)")
    )
    connection.execute(
        text("CREATE INDEX IF NOT EXISTS ix_auth_accounts_email ON auth_accounts (email)")
    )


def downgrade(connection: Connection) -> None:
    connection.execute(text("DROP INDEX IF EXISTS ix_auth_accounts_email"))
    connection.execute(text("DROP INDEX IF EXISTS ix_auth_accounts_uuid"))
    connection.execute(text("DROP TABLE IF EXISTS auth_accounts"))


if __name__ == "__main__":
    with engine.begin() as conn:
        upgrade(conn)
