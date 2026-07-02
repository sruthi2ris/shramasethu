from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class StatutoryFiling(Base, BaseMixin, TimestampMixin):
    __tablename__ = "statutory_filings"

    employer_id = Column(CHAR(36), ForeignKey("principal_employers.id"), nullable=False)
    filing_type = Column(String(20), nullable=False)
    filing_subtype = Column(String(50), nullable=True)
    period_month = Column(Integer, nullable=False)
    period_year = Column(Integer, nullable=False)
    status = Column(String(20), default="draft")
    submitted_at = Column(DateTime, nullable=True)
    reference_number = Column(String(100), nullable=True)
    total_amount = Column(Float, default=0.0)
    worker_count = Column(Integer, default=0)
    due_date = Column(DateTime, nullable=True)
    filed_by = Column(CHAR(36), nullable=True)
    error_log = Column(Text, nullable=True)
    response_data = Column(Text, nullable=True)

    employer = relationship("PrincipalEmployer")


class ComplianceFlag(Base, BaseMixin, TimestampMixin):
    __tablename__ = "compliance_flags"

    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=True)
    contractor_id = Column(CHAR(36), ForeignKey("contractors.id"), nullable=True)
    employer_id = Column(CHAR(36), ForeignKey("principal_employers.id"), nullable=True)
    flag_type = Column(String(50), nullable=False)
    severity = Column(String(20), default="medium")
    description = Column(Text, nullable=True)
    status = Column(String(20), default="open")
    resolved_at = Column(DateTime, nullable=True)
    resolved_by = Column(CHAR(36), nullable=True)
    resolution_notes = Column(Text, nullable=True)


class MinimumWageFloor(Base, BaseMixin, TimestampMixin):
    __tablename__ = "minimum_wage_floors"

    state = Column(String(50), nullable=False)
    skill_grade = Column(String(20), nullable=False)
    industry = Column(String(100), nullable=False)
    zone = Column(String(10), nullable=True)
    basic_wage = Column(Float, nullable=False)
    vda = Column(Float, default=0.0)
    effective_from = Column(DateTime, nullable=False)
    effective_to = Column(DateTime, nullable=True)


class ConfigSetting(Base, BaseMixin, TimestampMixin):
    __tablename__ = "config_settings"

    key = Column(String(100), unique=True, nullable=False)
    value = Column(String(500), nullable=False)
    description = Column(String(255), nullable=True)
    effective_from = Column(DateTime, nullable=False)
    effective_to = Column(DateTime, nullable=True)
