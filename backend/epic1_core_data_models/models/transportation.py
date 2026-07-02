from sqlalchemy import Column, String, Integer, Float, DateTime, ForeignKey, Text
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Trip(Base, BaseMixin, TimestampMixin):
    __tablename__ = "trips"

    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    driver_id = Column(CHAR(36), ForeignKey("users.id"), nullable=True)
    vehicle_number = Column(String(50), nullable=False)
    vehicle_capacity = Column(Integer, nullable=False)
    route_details = Column(Text, nullable=True)
    scheduled_start = Column(DateTime(timezone=True), nullable=False)
    estimated_duration_minutes = Column(Integer, nullable=True)
    status = Column(String(20), default="planned")  # planned, active, completed, cancelled
    actual_start = Column(DateTime(timezone=True), nullable=True)
    actual_end = Column(DateTime(timezone=True), nullable=True)
    vehicle_cost = Column(Float, default=0.0)
    driver_rate_per_hour = Column(Float, default=0.0)
    distance_km = Column(Float, default=0.0)
    total_cost = Column(Float, default=0.0)

    site = relationship("Site")
    driver = relationship("User")
    workers = relationship("TripWorker", back_populates="trip", cascade="all, delete-orphan")


class TripWorker(Base, BaseMixin, TimestampMixin):
    __tablename__ = "trip_workers"

    trip_id = Column(CHAR(36), ForeignKey("trips.id", ondelete="CASCADE"), nullable=False)
    worker_id = Column(CHAR(36), ForeignKey("workers.id"), nullable=False)
    pickup_point = Column(String(255), nullable=False)
    scheduled_pickup_time = Column(DateTime(timezone=True), nullable=False)
    boarded_at = Column(DateTime(timezone=True), nullable=True)
    boarding_lat = Column(String(20), nullable=True)
    boarding_lon = Column(String(20), nullable=True)
    status = Column(String(20), default="assigned")  # assigned, boarded, missed, cancelled

    trip = relationship("Trip", back_populates="workers")
    worker = relationship("Worker")
