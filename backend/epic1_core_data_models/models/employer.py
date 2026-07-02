from sqlalchemy import Column, String, Integer, ForeignKey
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class PrincipalEmployer(Base, BaseMixin, TimestampMixin):
    __tablename__ = "principal_employers"

    user_id = Column(CHAR(36), ForeignKey("users.id"), nullable=False, unique=True)
    legal_name = Column(String(255), nullable=False)
    registration_number = Column(String(100), nullable=True)
    state = Column(String(50), nullable=False)
    industry = Column(String(100), nullable=False)
    tan = Column(String(20), nullable=True)
    pan = Column(String(20), nullable=True)
    gstin = Column(String(20), nullable=True)
    epfo_code = Column(String(50), nullable=True)
    esic_code = Column(String(50), nullable=True)
    worker_count = Column(Integer, default=0)
    tier = Column(String(20), default="standard")

    user = relationship("User", backref="principal_employer_profile")
    sites = relationship("Site", back_populates="employer")
