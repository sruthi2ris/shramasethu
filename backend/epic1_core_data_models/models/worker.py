from sqlalchemy import Column, String, Integer, Float, Date, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Worker(Base, BaseMixin, TimestampMixin):
    __tablename__ = "workers"

    aadhaar_hash = Column(String(64), unique=True, nullable=True)
    aadhaar_verified = Column(Integer, default=0)
    face_photo_url = Column(String(500), nullable=True)
    full_name = Column(String(255), nullable=False)
    dob = Column(Date, nullable=True)
    gender = Column(String(10), nullable=True)
    phone = Column(String(20), nullable=True)
    bank_account = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    upi_id = Column(String(100), nullable=True)
    address = Column(Text, nullable=True)
    state = Column(String(50), nullable=True)
    skill_grade = Column(String(20), default="unskilled")
    skill_certifications = Column(Text, nullable=True)
    status = Column(String(20), default="active")
    current_employer_id = Column(CHAR(36), nullable=True)
    uan = Column(String(20), nullable=True)
    esic_number = Column(String(20), nullable=True)
    pan = Column(String(20), nullable=True)

    contractor_links = relationship("WorkerContractorLink", back_populates="worker")
    shifts = relationship("Shift", back_populates="worker")
    wage_lines = relationship("WageRunLine", back_populates="worker")
    consents = relationship("ConsentRecord", back_populates="worker")
    grievances = relationship("Grievance", back_populates="worker")
    incidents_reported = relationship("Incident", back_populates="reporter")


class WorkerContractorLink(Base, BaseMixin, TimestampMixin):
    __tablename__ = "worker_contractor_links"

    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    contractor_id = Column(CHAR(36), ForeignKey("contractors.id"), nullable=False)
    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    start_date = Column(Date, nullable=False)
    end_date = Column(Date, nullable=True)
    agreed_rate = Column(Float, nullable=True)
    rate_type = Column(String(20), default="daily")
    status = Column(String(20), default="active")

    worker = relationship("Worker", back_populates="contractor_links")
    contractor = relationship("Contractor", back_populates="worker_links")
    site = relationship("Site")
