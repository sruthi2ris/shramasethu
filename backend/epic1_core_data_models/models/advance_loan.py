from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class AdvanceRequest(Base, BaseMixin, TimestampMixin):
    __tablename__ = "advance_requests"

    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    contractor_id = Column(CHAR(36), ForeignKey("contractors.id"), nullable=False)
    amount_requested = Column(Float, nullable=False)
    amount_approved = Column(Float, nullable=True)
    status = Column(String(20), default="pending")  # pending, auto_approved, approved, rejected, disbursed, closed
    rejection_reason = Column(Text, nullable=True)
    approved_by = Column(CHAR(36), ForeignKey("users.id"), nullable=True)
    approved_at = Column(DateTime, nullable=True)
    disbursed_at = Column(DateTime, nullable=True)
    disbursement_method = Column(String(20), default="upi")
    repayment_percent = Column(Float, default=25.0)
    total_repayment = Column(Float, default=0.0)
    repaid_amount = Column(Float, default=0.0)
    repayment_schedule = Column(Text, nullable=True)

    worker = relationship("Worker")
    contractor = relationship("Contractor")
    approver = relationship("User")


class RepaymentInstallment(Base, BaseMixin, TimestampMixin):
    __tablename__ = "repayment_installments"

    advance_id = Column(CHAR(36), ForeignKey("advance_requests.id", ondelete="CASCADE"), nullable=False)
    wage_run_id = Column(CHAR(36), ForeignKey("wage_runs.id"), nullable=True)
    due_date = Column(DateTime, nullable=False)
    amount = Column(Float, nullable=False)
    paid_amount = Column(Float, default=0.0)
    status = Column(String(20), default="pending")  # pending, deducted, paid
    paid_at = Column(DateTime, nullable=True)

    advance = relationship("AdvanceRequest")
    wage_run = relationship("WageRun")
