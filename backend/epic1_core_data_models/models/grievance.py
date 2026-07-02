from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Grievance(Base, BaseMixin, TimestampMixin):
    __tablename__ = "grievances"

    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    category = Column(String(50), nullable=False)
    description = Column(Text, nullable=False)
    attachment_urls = Column(Text, nullable=True)
    is_anonymous = Column(Integer, default=0)
    tracking_id = Column(String(20), unique=True, nullable=False)
    current_stage = Column(String(20), default="contractor")
    status = Column(String(20), default="open")
    assigned_to = Column(CHAR(36), nullable=True)
    stage_deadline = Column(DateTime, nullable=True)
    resolved_at = Column(DateTime, nullable=True)
    resolution_notes = Column(Text, nullable=True)

    worker = relationship("Worker", back_populates="grievances")
    stages = relationship("GrievanceStage", back_populates="grievance")


class GrievanceStage(Base, BaseMixin, TimestampMixin):
    __tablename__ = "grievance_stages"

    grievance_id = Column(CHAR(36), ForeignKey("grievances.id"), nullable=False)
    stage_name = Column(String(20), nullable=False)
    assigned_to = Column(CHAR(36), nullable=True)
    deadline = Column(DateTime, nullable=True)
    status = Column(String(20), default="pending")
    entered_at = Column(DateTime, nullable=False)
    resolved_at = Column(DateTime, nullable=True)
    resolution = Column(Text, nullable=True)
    escalated_by = Column(String(50), default="system")

    grievance = relationship("Grievance", back_populates="stages")
