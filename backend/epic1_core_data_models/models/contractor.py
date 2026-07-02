from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Contractor(Base, BaseMixin, TimestampMixin):
    __tablename__ = "contractors"

    user_id = Column(CHAR(36), ForeignKey("users.id"), nullable=False, unique=True)
    legal_name = Column(String(255), nullable=False)
    entity_type = Column(String(20), default="individual", nullable=False)
    pan = Column(String(20), nullable=True)
    gstin = Column(String(20), nullable=True)
    bank_account = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    upi_id = Column(String(100), nullable=True)
    epfo_sub_code = Column(String(50), nullable=True)
    esic_sub_code = Column(String(50), nullable=True)
    tier = Column(String(20), default="free")
    status = Column(String(20), default="active")
    compliance_score = Column(Integer, default=100)

    user = relationship("User", backref="contractor_profile")
    site_links = relationship("SiteContractor", back_populates="contractor")
    worker_links = relationship("WorkerContractorLink", back_populates="contractor")
    wage_runs = relationship("WageRun", back_populates="contractor")
