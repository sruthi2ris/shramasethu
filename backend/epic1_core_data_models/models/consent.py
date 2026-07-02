from sqlalchemy import Column, String, Integer, DateTime, ForeignKey
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class ConsentRecord(Base, BaseMixin, TimestampMixin):
    __tablename__ = "consent_records"

    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    data_type = Column(String(32), nullable=False)
    purpose = Column(String(64), nullable=False)
    granted = Column(Integer, default=0)
    granted_at = Column(DateTime, nullable=True)
    revoked_at = Column(DateTime, nullable=True)
    channel = Column(String(16), nullable=False)
    language = Column(String(8), nullable=False)
    consent_version = Column(String(16), nullable=False)
    device_fingerprint = Column(String(64), nullable=True)
    ip_address = Column(String(45), nullable=True)

    worker = relationship("Worker", back_populates="consents")
