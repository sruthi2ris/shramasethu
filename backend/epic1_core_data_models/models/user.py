import enum

from sqlalchemy import Column, String, Boolean, DateTime, ForeignKey, Enum
from sqlalchemy.dialects.mysql import CHAR
from sqlalchemy.orm import relationship

from epic1_core_data_models.database import Base
from epic1_core_data_models.models.base import BaseMixin, TimestampMixin


class UserType(str, enum.Enum):
    PRINCIPAL_EMPLOYER = "principal_employer"
    CONTRACTOR = "contractor"
    WORKER = "worker"
    SITE_ENGINEER = "site_engineer"
    SITE_SUPERVISOR = "site_supervisor"
    LABOUR_INSPECTOR = "labour_inspector"
    UNION_REP = "union_rep"
    SYSTEM_ADMIN = "system_admin"


class User(Base, BaseMixin, TimestampMixin):
    __tablename__ = "users"

    username = Column(String(100), unique=True, nullable=True, index=True)
    email = Column(String(255), unique=True, nullable=True)
    phone = Column(String(20), unique=True, nullable=False, index=True)
    password_hash = Column(String(255), nullable=False)
    full_name = Column(String(255), nullable=False)
    user_type = Column(Enum(UserType), nullable=False)
    is_active = Column(Boolean, default=True, nullable=False)
    is_verified = Column(Boolean, default=False, nullable=False)
    language_preference = Column(String(10), default="en")
    device_fingerprint = Column(String(255), nullable=True)
    last_login_at = Column(DateTime(timezone=True), nullable=True)

    roles = relationship("Role", secondary="user_roles", back_populates="users")


class Role(Base, BaseMixin, TimestampMixin):
    __tablename__ = "roles"

    name = Column(String(100), unique=True, nullable=False)
    description = Column(String(255), nullable=True)
    is_system = Column(Boolean, default=False, nullable=False)

    users = relationship("User", secondary="user_roles", back_populates="roles")
    permissions = relationship("Permission", secondary="role_permissions", back_populates="roles")


class Permission(Base, BaseMixin, TimestampMixin):
    __tablename__ = "permissions"

    code = Column(String(100), unique=True, nullable=False)
    name = Column(String(255), nullable=False)
    resource = Column(String(100), nullable=False)
    action = Column(String(50), nullable=False)

    roles = relationship("Role", secondary="role_permissions", back_populates="permissions")


class UserRole(Base):
    __tablename__ = "user_roles"

    user_id = Column(CHAR(36), ForeignKey("users.id", ondelete="CASCADE"), primary_key=True)
    role_id = Column(CHAR(36), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)


class RolePermission(Base):
    __tablename__ = "role_permissions"

    role_id = Column(CHAR(36), ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True)
    permission_id = Column(CHAR(36), ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True)
