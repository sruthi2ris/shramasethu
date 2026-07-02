from datetime import datetime, timezone

from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Shift(Base, BaseMixin, TimestampMixin):
    __tablename__ = "shifts"

    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    contractor_id = Column(CHAR(36), ForeignKey("contractors.id"), nullable=False)
    scheduled_start = Column(DateTime(timezone=True), nullable=True)
    scheduled_end = Column(DateTime(timezone=True), nullable=True)
    break_minutes = Column(Integer, default=0)
    checkin_at = Column(DateTime(timezone=True), nullable=True)
    checkout_at = Column(DateTime(timezone=True), nullable=True)
    checkin_method = Column(String(20), default="app_qr")
    checkin_gps_lat = Column(String(20), nullable=True)
    checkin_gps_lng = Column(String(20), nullable=True)
    checkout_gps_lat = Column(String(20), nullable=True)
    checkout_gps_lng = Column(String(20), nullable=True)
    hours_worked = Column(Float, default=0.0)
    overtime_hours = Column(Float, default=0.0)
    overtime_approved = Column(Integer, default=0)
    overtime_approved_at = Column(DateTime(timezone=True), nullable=True)
    actual_break_minutes = Column(Integer, nullable=True)
    break_waived = Column(Integer, default=0)
    break_waived_by = Column(CHAR(36), nullable=True)
    face_confidence_score = Column(Float, nullable=True)
    liveness_score = Column(Float, nullable=True)
    device_fingerprint = Column(String(255), nullable=True)
    is_offline = Column(Integer, default=0)
    offline_hash = Column(String(64), nullable=True)
    sync_status = Column(String(20), default="synced")
    status = Column(String(20), default="active")
    notes = Column(Text, nullable=True)

    worker = relationship("Worker", back_populates="shifts")
    site = relationship("Site", back_populates="shifts")
    contractor = relationship("Contractor")
