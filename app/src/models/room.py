from sqlalchemy import Column, String, DateTime, text
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.sql import func
from ..core.database import Base
import uuid
import ulid


def generate_public_ref():
    return f"uref_{ulid.new()}"


class Room(Base):
    __tablename__ = "rooms"

    id = Column(UUID(as_uuid=True), primary_key=True, default=uuid.uuid4, index=True)
    public_ref = Column(
        String(50), unique=True, nullable=False, default=generate_public_ref, index=True
    )

    owner_id = Column(UUID(as_uuid=True), nullable=False, index=True)

    title = Column(String(30), nullable=False)
    from_loc = Column(String(20), nullable=False)
    to_loc = Column(String(20), nullable=False)
    time_from = Column(
        DateTime(timezone=False),
        server_default=text("TIMEZONE('Asia/Seoul', now())"),
        nullable=False,
    )
    time_to = Column(
        DateTime(timezone=False),
        server_default=text("TIMEZONE('Asia/Seoul', now())"),
        nullable=False,
    )
    status = Column(String(20), nullable=False)
    created_at = Column(
        DateTime(timezone=False),
        server_default=text("TIMEZONE('Asia/Seoul', now())"),
        nullable=False,
    )
