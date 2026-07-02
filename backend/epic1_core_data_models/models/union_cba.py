from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Union(Base, BaseMixin, TimestampMixin):
    __tablename__ = "unions"

    name = Column(String(255), nullable=False)
    registration_number = Column(String(100), unique=True, nullable=True)
    address = Column(Text, nullable=True)
    bank_account = Column(String(50), nullable=True)
    bank_ifsc = Column(String(20), nullable=True)
    contact_phone = Column(String(20), nullable=True)
    contact_email = Column(String(255), nullable=True)
    status = Column(String(20), default="active")  # active, inactive


class UnionMembership(Base, BaseMixin, TimestampMixin):
    __tablename__ = "union_memberships"

    union_id = Column(CHAR(36), ForeignKey("unions.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    membership_start_date = Column(DateTime, nullable=False)
    subscription_amount = Column(Float, default=0.0)
    subscription_frequency = Column(String(20), default="monthly")  # monthly, weekly, per_pay_cycle
    cba_coverage_scope = Column(Text, nullable=True)
    status = Column(String(20), default="active")  # active, inactive, cancelled
    cancelled_at = Column(DateTime, nullable=True)

    union = relationship("Union")
    worker = relationship("Worker")


class CollectiveBargainingAgreement(Base, BaseMixin, TimestampMixin):
    __tablename__ = "cba_agreements"

    union_id = Column(CHAR(36), ForeignKey("unions.id", ondelete="CASCADE"), nullable=False)
    name = Column(String(255), nullable=False)
    effective_from = Column(DateTime, nullable=False)
    effective_to = Column(DateTime, nullable=True)
    minimum_wage_floor = Column(Float, nullable=True)
    overtime_premium_percent = Column(Float, nullable=True)
    working_hours_limit = Column(Integer, nullable=True)
    safety_conditions = Column(Text, nullable=True)
    status = Column(String(20), default="active")  # active, expired, pending_renewal

    union = relationship("Union")


class SubscriptionDeduction(Base, BaseMixin, TimestampMixin):
    __tablename__ = "subscription_deductions"

    membership_id = Column(CHAR(36), ForeignKey("union_memberships.id", ondelete="CASCADE"), nullable=False)
    wage_run_id = Column(CHAR(36), ForeignKey("wage_runs.id"), nullable=True)
    amount = Column(Float, nullable=False)
    deducted_at = Column(DateTime, nullable=True)
    remitted = Column(Boolean, default=False)
    remitted_at = Column(DateTime, nullable=True)

    membership = relationship("UnionMembership")
    wage_run = relationship("WageRun")
