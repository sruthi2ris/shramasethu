from sqlalchemy import Column, String, DateTime, Integer
from sqlalchemy.dialects.mysql import CHAR

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin


class PendingRegistration(Base, BaseMixin):
    __tablename__ = "pending_registrations"

    email = Column(String(255), nullable=False)
    phone = Column(String(20), nullable=True)
    full_name = Column(String(255), nullable=True)
    user_type = Column(String(20), nullable=True)
    otp_hash = Column(String(255), nullable=False)
    otp_attempts = Column(Integer, default=0)
    otp_expires_at = Column(DateTime(timezone=True), nullable=False)
    status = Column(String(20), default="pending")  # pending, verified, completed, expired
