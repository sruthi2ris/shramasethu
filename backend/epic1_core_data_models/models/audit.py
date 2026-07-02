from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, BigInteger, DateTime, JSON
from sqlalchemy.dialects.mysql import CHAR

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin


class AuditLog(Base, BaseMixin):
    __tablename__ = "audit_logs"

    shard_id = Column(Integer, nullable=False)
    sequence_id = Column(BigInteger, nullable=False)
    entry_hash = Column(String(64), nullable=False)
    prev_hash = Column(String(64), nullable=True)
    server_timestamp = Column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    actor_id = Column(CHAR(36), nullable=False)
    action_type = Column(String(32), nullable=False)
    entity_type = Column(String(32), nullable=False)
    entity_id = Column(CHAR(36), nullable=True)
    before_state = Column(JSON, nullable=True)
    after_state = Column(JSON, nullable=True)
    extra_data = Column(JSON, nullable=True)
