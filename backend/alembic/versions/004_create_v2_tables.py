"""Create v2 tables - food_provision, health_checkup, advance_loan, union_cba

Revision ID: 004
Revises: 60f998b738dc
Create Date: 2026-06-24
"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.mysql import CHAR

revision: str = "004"
down_revision: Union[str, None] = "60f998b738dc"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    # Pending Registrations (email OTP flow)
    op.create_table(
        "pending_registrations",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("email", sa.String(255), nullable=False),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("full_name", sa.String(255), nullable=True),
        sa.Column("user_type", sa.String(20), nullable=True),
        sa.Column("otp_hash", sa.String(255), nullable=False),
        sa.Column("otp_attempts", sa.Integer, default=0),
        sa.Column("otp_expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("status", sa.String(20), default="pending"),
    )

    # Food Provision
    op.create_table(
        "meal_plans",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("meal_date", sa.DateTime, nullable=False),
        sa.Column("meal_type", sa.String(20), nullable=False),
        sa.Column("planned_veg", sa.Integer, default=0),
        sa.Column("planned_nonveg", sa.Integer, default=0),
        sa.Column("confirmed_veg", sa.Integer, default=0),
        sa.Column("confirmed_nonveg", sa.Integer, default=0),
        sa.Column("meal_time", sa.DateTime, nullable=True),
        sa.Column("vendor_name", sa.String(255), nullable=True),
        sa.Column("vendor_contact", sa.String(20), nullable=True),
        sa.Column("status", sa.String(20), default="planned"),
        sa.Column("locked_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "meal_preferences",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("meal_plan_id", CHAR(36), sa.ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("preference", sa.String(10), nullable=False),
        sa.Column("confirmed_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "meal_deliveries",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("meal_plan_id", CHAR(36), sa.ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("delivered_veg", sa.Integer, default=0),
        sa.Column("delivered_nonveg", sa.Integer, default=0),
        sa.Column("photo_url", sa.String(500), nullable=True),
        sa.Column("delivered_at", sa.DateTime, nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), default="pending"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "meal_receipts",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("meal_plan_id", CHAR(36), sa.ForeignKey("meal_plans.id", ondelete="CASCADE"), nullable=False),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("received", sa.Boolean, default=True),
        sa.Column("confirmed_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Health Checkup
    op.create_table(
        "health_checkups",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("scheduled_date", sa.DateTime, nullable=False),
        sa.Column("checkup_type", sa.String(20), nullable=False),
        sa.Column("status", sa.String(20), default="scheduled"),
        sa.Column("hospital_name", sa.String(255), nullable=True),
        sa.Column("hospital_id", sa.String(100), nullable=True),
        sa.Column("doctor_name", sa.String(255), nullable=True),
        sa.Column("report_url", sa.String(500), nullable=True),
        sa.Column("fit_status", sa.String(20), nullable=True),
        sa.Column("restrictions", sa.Text, nullable=True),
        sa.Column("reschedule_count", sa.Integer, default=0),
        sa.Column("due_date", sa.DateTime, nullable=True),
        sa.Column("completed_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Advance & Loan
    op.create_table(
        "advance_requests",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("contractor_id", CHAR(36), sa.ForeignKey("contractors.id"), nullable=False),
        sa.Column("amount_requested", sa.Float, nullable=False),
        sa.Column("amount_approved", sa.Float, nullable=True),
        sa.Column("status", sa.String(20), default="pending"),
        sa.Column("rejection_reason", sa.Text, nullable=True),
        sa.Column("approved_by", CHAR(36), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("approved_at", sa.DateTime, nullable=True),
        sa.Column("disbursed_at", sa.DateTime, nullable=True),
        sa.Column("disbursement_method", sa.String(20), default="upi"),
        sa.Column("repayment_percent", sa.Float, default=25.0),
        sa.Column("total_repayment", sa.Float, default=0.0),
        sa.Column("repaid_amount", sa.Float, default=0.0),
        sa.Column("repayment_schedule", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "repayment_installments",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("advance_id", CHAR(36), sa.ForeignKey("advance_requests.id", ondelete="CASCADE"), nullable=False),
        sa.Column("wage_run_id", CHAR(36), sa.ForeignKey("wage_runs.id"), nullable=True),
        sa.Column("due_date", sa.DateTime, nullable=False),
        sa.Column("amount", sa.Float, nullable=False),
        sa.Column("paid_amount", sa.Float, default=0.0),
        sa.Column("status", sa.String(20), default="pending"),
        sa.Column("paid_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    # Union & CBA
    op.create_table(
        "unions",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("registration_number", sa.String(100), unique=True, nullable=True),
        sa.Column("address", sa.Text, nullable=True),
        sa.Column("bank_account", sa.String(50), nullable=True),
        sa.Column("bank_ifsc", sa.String(20), nullable=True),
        sa.Column("contact_phone", sa.String(20), nullable=True),
        sa.Column("contact_email", sa.String(255), nullable=True),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "union_memberships",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("union_id", CHAR(36), sa.ForeignKey("unions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("membership_start_date", sa.DateTime, nullable=False),
        sa.Column("subscription_amount", sa.Float, default=0.0),
        sa.Column("subscription_frequency", sa.String(20), default="monthly"),
        sa.Column("cba_coverage_scope", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("cancelled_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "cba_agreements",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("union_id", CHAR(36), sa.ForeignKey("unions.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("effective_from", sa.DateTime, nullable=False),
        sa.Column("effective_to", sa.DateTime, nullable=True),
        sa.Column("minimum_wage_floor", sa.Float, nullable=True),
        sa.Column("overtime_premium_percent", sa.Float, nullable=True),
        sa.Column("working_hours_limit", sa.Integer, nullable=True),
        sa.Column("safety_conditions", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_table(
        "subscription_deductions",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("membership_id", CHAR(36), sa.ForeignKey("union_memberships.id", ondelete="CASCADE"), nullable=False),
        sa.Column("wage_run_id", CHAR(36), sa.ForeignKey("wage_runs.id"), nullable=True),
        sa.Column("amount", sa.Float, nullable=False),
        sa.Column("deducted_at", sa.DateTime, nullable=True),
        sa.Column("remitted", sa.Boolean, default=False),
        sa.Column("remitted_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )


def downgrade() -> None:
    op.drop_table("pending_registrations")
    op.drop_table("subscription_deductions")
    op.drop_table("cba_agreements")
    op.drop_table("union_memberships")
    op.drop_table("unions")
    op.drop_table("repayment_installments")
    op.drop_table("advance_requests")
    op.drop_table("health_checkups")
    op.drop_table("meal_receipts")
    op.drop_table("meal_deliveries")
    op.drop_table("meal_preferences")
    op.drop_table("meal_plans")
