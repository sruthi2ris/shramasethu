from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class WageRun(Base, BaseMixin, TimestampMixin):
    __tablename__ = "wage_runs"

    contractor_id = Column(CHAR(36), ForeignKey("contractors.id"), nullable=False)
    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    period_start = Column(DateTime, nullable=False)
    period_end = Column(DateTime, nullable=False)
    status = Column(String(20), default="draft")
    total_gross = Column(Float, default=0.0)
    total_net = Column(Float, default=0.0)
    total_epf = Column(Float, default=0.0)
    total_esi = Column(Float, default=0.0)
    total_tds = Column(Float, default=0.0)
    total_pt = Column(Float, default=0.0)
    total_cess = Column(Float, default=0.0)
    total_union_sub = Column(Float, default=0.0)
    total_advance_deduction = Column(Float, default=0.0)
    disbursement_initiated_at = Column(DateTime, nullable=True)
    disbursement_completed_at = Column(DateTime, nullable=True)
    sla_deadline = Column(DateTime, nullable=True)
    sla_alert_sent = Column(Integer, default=0)
    approved_at = Column(DateTime, nullable=True)
    approved_by = Column(CHAR(36), nullable=True)
    notes = Column(Text, nullable=True)

    contractor = relationship("Contractor", back_populates="wage_runs")
    site = relationship("Site")
    lines = relationship("WageRunLine", back_populates="wage_run")


class WageRunLine(Base, BaseMixin, TimestampMixin):
    __tablename__ = "wage_run_lines"

    wage_run_id = Column(CHAR(36), ForeignKey("wage_runs.id"), nullable=False)
    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    total_hours = Column(Float, default=0.0)
    regular_hours = Column(Float, default=0.0)
    overtime_hours = Column(Float, default=0.0)
    agreed_rate = Column(Float, nullable=True)
    applied_rate = Column(Float, nullable=True)
    rate_source = Column(String(50), nullable=True)
    gross_wages = Column(Float, default=0.0)
    epf_employee = Column(Float, default=0.0)
    eps_employer = Column(Float, default=0.0)
    epf_employer = Column(Float, default=0.0)
    epf_admin = Column(Float, default=0.0)
    edli_admin = Column(Float, default=0.0)
    esic_employee = Column(Float, default=0.0)
    esic_employer = Column(Float, default=0.0)
    tds_192 = Column(Float, default=0.0)
    professional_tax = Column(Float, default=0.0)
    labour_cess = Column(Float, default=0.0)
    union_subscription = Column(Float, default=0.0)
    advance_deduction = Column(Float, default=0.0)
    bonus = Column(Float, default=0.0)
    allowances = Column(Float, default=0.0)
    net_pay = Column(Float, default=0.0)
    min_wage_floor = Column(Float, nullable=True)
    min_wage_state = Column(String(50), nullable=True)
    min_wage_grade = Column(String(20), nullable=True)

    wage_run = relationship("WageRun", back_populates="lines")
    worker = relationship("Worker", back_populates="wage_lines")
