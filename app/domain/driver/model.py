import uuid
from app.core.database import Base
from sqlalchemy import Column, Integer, String, Boolean, DateTime, func


class Driver(Base):
    __tablename__ ="driver"

    id = Column(Integer, primary_key=True, autoincrement=True)
    uuid = Column(
        String(36),
        unique=True,
        nullable=False,
        index=True,
        default=lambda: str(uuid.uuid4()),
    )
    name = Column(String(100), unique=True, nullable=False)
    age = Column(Integer, nullable=True, default=18)
    phone = Column(String(12), nullable=True)
    address = Column(String(255), nullable=False)
    license_number = Column(String(50), unique=True, nullable=False)
    status = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime(timezone=True), server_default=func.now(), nullable=False)
    updated_at = Column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )
    