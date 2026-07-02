from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Incident(Base, BaseMixin, TimestampMixin):
    __tablename__ = "incidents"

    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    reported_by = Column(CHAR(36), ForeignKey("workers.id"), nullable=True)
    category = Column(String(50), nullable=False)
    severity = Column(String(20), default="minor")
    description = Column(Text, nullable=True)
    photo_urls = Column(Text, nullable=True)
    latitude = Column(String(20), nullable=True)
    longitude = Column(String(20), nullable=True)
    incident_datetime = Column(DateTime, nullable=False)
    is_emergency = Column(Integer, default=0)
    status = Column(String(20), default="reported")

    reported_to_p1_at = Column(DateTime, nullable=True)
    reported_to_p4_at = Column(DateTime, nullable=True)
    safety_officer_assigned = Column(CHAR(36), nullable=True)

    root_cause = Column(Text, nullable=True)
    corrective_actions = Column(Text, nullable=True)
    preventive_measures = Column(Text, nullable=True)
    investigation_deadline = Column(DateTime, nullable=True)
    investigation_completed_at = Column(DateTime, nullable=True)

    insurance_claim_filed = Column(Integer, default=0)
    insurance_claim_id = Column(String(100), nullable=True)
    insurance_claim_status = Column(String(20), nullable=True)
    insurance_filed_at = Column(DateTime, nullable=True)

    site = relationship("Site")
    reporter = relationship("Worker", back_populates="incidents_reported")
