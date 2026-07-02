import secrets
import string
from datetime import datetime, timezone

from sqlalchemy import Column, DateTime
from sqlalchemy.dialects.mysql import CHAR

from epic1_core_data_models.database import Base

ALPHANUMERIC = string.ascii_uppercase + string.digits


def generate_id(prefix: str = "", length: int = 12) -> str:
    token = "".join(secrets.choice(ALPHANUMERIC) for _ in range(length))
    return f"{prefix}{token}"


class BaseMixin:
    id = Column(CHAR(36), primary_key=True, default=lambda: generate_id())


class TimestampMixin:
    created_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    updated_at = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
