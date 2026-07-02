from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text, Boolean
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class MealPlan(Base, BaseMixin, TimestampMixin):
    __tablename__ = "meal_plans"

    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    meal_date = Column(DateTime, nullable=False)
    meal_type = Column(String(20), nullable=False)  # breakfast, lunch, dinner
    planned_veg = Column(Integer, default=0)
    planned_nonveg = Column(Integer, default=0)
    confirmed_veg = Column(Integer, default=0)
    confirmed_nonveg = Column(Integer, default=0)
    meal_time = Column(DateTime, nullable=True)
    vendor_name = Column(String(255), nullable=True)
    vendor_contact = Column(String(20), nullable=True)
    status = Column(String(20), default="planned")  # planned, confirmed, locked, delivered, reconciled
    locked_at = Column(DateTime, nullable=True)

    site = relationship("Site")


class MealPreference(Base, BaseMixin, TimestampMixin):
    __tablename__ = "meal_preferences"

    meal_plan_id = Column(CHAR(36), ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    preference = Column(String(10), nullable=False)  # veg, nonveg
    confirmed_at = Column(DateTime, nullable=True)

    meal_plan = relationship("MealPlan")
    worker = relationship("Worker")


class MealDelivery(Base, BaseMixin, TimestampMixin):
    __tablename__ = "meal_deliveries"

    meal_plan_id = Column(CHAR(36), ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False)
    delivered_veg = Column(Integer, default=0)
    delivered_nonveg = Column(Integer, default=0)
    photo_url = Column(String(500), nullable=True)
    delivered_at = Column(DateTime, nullable=True)
    notes = Column(Text, nullable=True)
    status = Column(String(20), default="pending")  # pending, delivered, verified

    meal_plan = relationship("MealPlan")


class MealReceipt(Base, BaseMixin, TimestampMixin):
    __tablename__ = "meal_receipts"

    meal_plan_id = Column(CHAR(36), ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    received = Column(Boolean, default=True)
    confirmed_at = Column(DateTime, nullable=True)

    meal_plan = relationship("MealPlan")
    worker = relationship("Worker")
