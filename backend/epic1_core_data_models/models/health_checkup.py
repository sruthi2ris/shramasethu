from sqlalchemy import Column, String, Integer, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class HealthCheckup(Base, BaseMixin, TimestampMixin):
    __tablename__ = "health_checkups"

    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    scheduled_date = Column(DateTime, nullable=False)
    checkup_type = Column(String(20), nullable=False)  # annual, pre_employment, role_based
    status = Column(String(20), default="scheduled")  # scheduled, completed, cancelled
    hospital_name = Column(String(255), nullable=True)
    hospital_id = Column(String(100), nullable=True)
    doctor_name = Column(String(255), nullable=True)
    report_url = Column(String(500), nullable=True)
    fit_status = Column(String(20), nullable=True)  # fit, unfit, restricted
    restrictions = Column(Text, nullable=True)
    reschedule_count = Column(Integer, default=0)
    due_date = Column(DateTime, nullable=True)
    completed_at = Column(DateTime, nullable=True)

    worker = relationship("Worker")
    site = relationship("Site")
