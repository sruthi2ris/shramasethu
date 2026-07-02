"""Fix audit_logs.metadata -> extra_data, add missing shift columns

Revision ID: 002
Revises: 001
Create Date: 2026-06-23
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.mysql import CHAR, JSON

revision: str = "002"
down_revision: Union[str, None] = "001"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.alter_column("audit_logs", "metadata", new_column_name="extra_data", existing_type=JSON)

    op.add_column("shifts", sa.Column("overtime_approved_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("shifts", sa.Column("break_waived_by", CHAR(36), nullable=True))


def downgrade() -> None:
    op.drop_column("shifts", "break_waived_by")
    op.drop_column("shifts", "overtime_approved_at")
    op.alter_column("audit_logs", "extra_data", new_column_name="metadata", existing_type=JSON)
