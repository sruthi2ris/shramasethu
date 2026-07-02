from sqlalchemy import Column, String, Integer, Text, ForeignKey, Boolean
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class Site(Base, BaseMixin, TimestampMixin):
    __tablename__ = "sites"

    employer_id = Column(CHAR(36), ForeignKey("principal_employers.id"), nullable=False)
    name = Column(String(255), nullable=False)
    address = Column(Text, nullable=True)
    geofence_polygon = Column(Text, nullable=True)
    latitude = Column(String(20), nullable=True)
    longitude = Column(String(20), nullable=True)
    geofence_radius_meters = Column(Integer, default=100)
    state = Column(String(50), nullable=False)
    site_type = Column(String(20), default="construction")
    applicable_act = Column(String(50), nullable=True)
    status = Column(String(20), default="active")

    employer = relationship("PrincipalEmployer", back_populates="sites")
    contractor_links = relationship("SiteContractor", back_populates="site")
    shifts = relationship("Shift", back_populates="site")
    staff = relationship("SiteStaff", back_populates="site")


class SiteContractor(Base, BaseMixin, TimestampMixin):
    __tablename__ = "site_contractors"

    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    contractor_id = Column(CHAR(36), ForeignKey("contractors.id"), nullable=False)
    max_worker_count = Column(Integer, nullable=True)
    status = Column(String(20), default="active")

    site = relationship("Site", back_populates="contractor_links")
    contractor = relationship("Contractor", back_populates="site_links")


class SiteStaff(Base, BaseMixin, TimestampMixin):
    __tablename__ = "site_staff"

    site_id = Column(CHAR(36), ForeignKey("sites.id"), nullable=False)
    user_id = Column(CHAR(36), ForeignKey("users.id"), nullable=False)
    role = Column(String(50), nullable=False)
    can_approve_overtime = Column(Boolean, default=False)
    can_manage_shifts = Column(Boolean, default=False)
    can_override_attendance = Column(Boolean, default=False)
    is_active = Column(Boolean, default=True)

    site = relationship("Site", back_populates="staff")
    user = relationship("User")
