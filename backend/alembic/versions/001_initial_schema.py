"""Initial schema - create all tables

Revision ID: 001
Revises:
Create Date: 2026-06-23
"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects.mysql import CHAR, JSON

revision: str = "001"
down_revision: Union[str, None] = None
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("email", sa.String(255), unique=True, nullable=True),
        sa.Column("phone", sa.String(20), unique=True, nullable=False, index=True),
        sa.Column("password_hash", sa.String(255), nullable=False),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("user_type", sa.String(20), nullable=False),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("is_verified", sa.Boolean, default=False),
        sa.Column("language_preference", sa.String(10), default="en"),
        sa.Column("device_fingerprint", sa.String(255), nullable=True),
        sa.Column("last_login_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "roles",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("name", sa.String(100), unique=True, nullable=False),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("is_system", sa.Boolean, default=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "permissions",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("code", sa.String(100), unique=True, nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("resource", sa.String(100), nullable=False),
        sa.Column("action", sa.String(50), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "user_roles",
        sa.Column("user_id", CHAR(36), sa.ForeignKey("users.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("role_id", CHAR(36), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
    )

    op.create_table(
        "role_permissions",
        sa.Column("role_id", CHAR(36), sa.ForeignKey("roles.id", ondelete="CASCADE"), primary_key=True),
        sa.Column("permission_id", CHAR(36), sa.ForeignKey("permissions.id", ondelete="CASCADE"), primary_key=True),
    )

    op.create_table(
        "principal_employers",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("user_id", CHAR(36), sa.ForeignKey("users.id"), unique=True, nullable=False),
        sa.Column("legal_name", sa.String(255), nullable=False),
        sa.Column("registration_number", sa.String(100), nullable=True),
        sa.Column("state", sa.String(50), nullable=False),
        sa.Column("industry", sa.String(100), nullable=False),
        sa.Column("tan", sa.String(20), nullable=True),
        sa.Column("pan", sa.String(20), nullable=True),
        sa.Column("gstin", sa.String(20), nullable=True),
        sa.Column("epfo_code", sa.String(50), nullable=True),
        sa.Column("esic_code", sa.String(50), nullable=True),
        sa.Column("worker_count", sa.Integer, default=0),
        sa.Column("tier", sa.String(20), default="standard"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "contractors",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("user_id", CHAR(36), sa.ForeignKey("users.id"), unique=True, nullable=False),
        sa.Column("legal_name", sa.String(255), nullable=False),
        sa.Column("pan", sa.String(20), nullable=True),
        sa.Column("gstin", sa.String(20), nullable=True),
        sa.Column("bank_account", sa.String(50), nullable=True),
        sa.Column("bank_ifsc", sa.String(20), nullable=True),
        sa.Column("upi_id", sa.String(100), nullable=True),
        sa.Column("epfo_sub_code", sa.String(50), nullable=True),
        sa.Column("esic_sub_code", sa.String(50), nullable=True),
        sa.Column("tier", sa.String(20), default="free"),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("compliance_score", sa.Integer, default=100),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "sites",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("employer_id", CHAR(36), sa.ForeignKey("principal_employers.id"), nullable=False),
        sa.Column("name", sa.String(255), nullable=False),
        sa.Column("address", sa.Text, nullable=True),
        sa.Column("geofence_polygon", sa.Text, nullable=True),
        sa.Column("latitude", sa.String(20), nullable=True),
        sa.Column("longitude", sa.String(20), nullable=True),
        sa.Column("geofence_radius_meters", sa.Integer, default=100),
        sa.Column("state", sa.String(50), nullable=False),
        sa.Column("site_type", sa.String(20), default="construction"),
        sa.Column("applicable_act", sa.String(50), nullable=True),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "site_contractors",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("contractor_id", CHAR(36), sa.ForeignKey("contractors.id"), nullable=False),
        sa.Column("max_worker_count", sa.Integer, nullable=True),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "site_staff",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("user_id", CHAR(36), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("role", sa.String(50), nullable=False),
        sa.Column("can_approve_overtime", sa.Boolean, default=False),
        sa.Column("can_manage_shifts", sa.Boolean, default=False),
        sa.Column("can_override_attendance", sa.Boolean, default=False),
        sa.Column("is_active", sa.Boolean, default=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "workers",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("aadhaar_hash", sa.String(64), unique=True, nullable=True),
        sa.Column("aadhaar_verified", sa.Integer, default=0),
        sa.Column("face_photo_url", sa.String(500), nullable=True),
        sa.Column("full_name", sa.String(255), nullable=False),
        sa.Column("dob", sa.Date, nullable=True),
        sa.Column("gender", sa.String(10), nullable=True),
        sa.Column("phone", sa.String(20), nullable=True),
        sa.Column("bank_account", sa.String(50), nullable=True),
        sa.Column("bank_ifsc", sa.String(20), nullable=True),
        sa.Column("upi_id", sa.String(100), nullable=True),
        sa.Column("address", sa.Text, nullable=True),
        sa.Column("state", sa.String(50), nullable=True),
        sa.Column("skill_grade", sa.String(20), default="unskilled"),
        sa.Column("skill_certifications", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("current_employer_id", CHAR(36), nullable=True),
        sa.Column("uan", sa.String(20), nullable=True),
        sa.Column("esic_number", sa.String(20), nullable=True),
        sa.Column("pan", sa.String(20), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "worker_contractor_links",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("contractor_id", CHAR(36), sa.ForeignKey("contractors.id"), nullable=False),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("start_date", sa.Date, nullable=False),
        sa.Column("end_date", sa.Date, nullable=True),
        sa.Column("agreed_rate", sa.Float, nullable=True),
        sa.Column("rate_type", sa.String(20), default="daily"),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "shifts",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("contractor_id", CHAR(36), sa.ForeignKey("contractors.id"), nullable=False),
        sa.Column("scheduled_start", sa.DateTime(timezone=True), nullable=True),
        sa.Column("scheduled_end", sa.DateTime(timezone=True), nullable=True),
        sa.Column("break_minutes", sa.Integer, default=0),
        sa.Column("checkin_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("checkout_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("checkin_method", sa.String(20), default="app_qr"),
        sa.Column("checkin_gps_lat", sa.String(20), nullable=True),
        sa.Column("checkin_gps_lng", sa.String(20), nullable=True),
        sa.Column("checkout_gps_lat", sa.String(20), nullable=True),
        sa.Column("checkout_gps_lng", sa.String(20), nullable=True),
        sa.Column("hours_worked", sa.Float, default=0.0),
        sa.Column("overtime_hours", sa.Float, default=0.0),
        sa.Column("overtime_approved", sa.Integer, default=0),
        sa.Column("actual_break_minutes", sa.Integer, nullable=True),
        sa.Column("break_waived", sa.Integer, default=0),
        sa.Column("face_confidence_score", sa.Float, nullable=True),
        sa.Column("liveness_score", sa.Float, nullable=True),
        sa.Column("device_fingerprint", sa.String(255), nullable=True),
        sa.Column("is_offline", sa.Integer, default=0),
        sa.Column("offline_hash", sa.String(64), nullable=True),
        sa.Column("sync_status", sa.String(20), default="synced"),
        sa.Column("status", sa.String(20), default="active"),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "wage_runs",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("contractor_id", CHAR(36), sa.ForeignKey("contractors.id"), nullable=False),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("period_start", sa.DateTime, nullable=False),
        sa.Column("period_end", sa.DateTime, nullable=False),
        sa.Column("status", sa.String(20), default="draft"),
        sa.Column("total_gross", sa.Float, default=0.0),
        sa.Column("total_net", sa.Float, default=0.0),
        sa.Column("total_epf", sa.Float, default=0.0),
        sa.Column("total_esi", sa.Float, default=0.0),
        sa.Column("total_tds", sa.Float, default=0.0),
        sa.Column("total_pt", sa.Float, default=0.0),
        sa.Column("total_cess", sa.Float, default=0.0),
        sa.Column("total_union_sub", sa.Float, default=0.0),
        sa.Column("total_advance_deduction", sa.Float, default=0.0),
        sa.Column("disbursement_initiated_at", sa.DateTime, nullable=True),
        sa.Column("disbursement_completed_at", sa.DateTime, nullable=True),
        sa.Column("sla_deadline", sa.DateTime, nullable=True),
        sa.Column("sla_alert_sent", sa.Integer, default=0),
        sa.Column("approved_at", sa.DateTime, nullable=True),
        sa.Column("approved_by", CHAR(36), nullable=True),
        sa.Column("notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "wage_run_lines",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("wage_run_id", CHAR(36), sa.ForeignKey("wage_runs.id"), nullable=False),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("total_hours", sa.Float, default=0.0),
        sa.Column("regular_hours", sa.Float, default=0.0),
        sa.Column("overtime_hours", sa.Float, default=0.0),
        sa.Column("agreed_rate", sa.Float, nullable=True),
        sa.Column("applied_rate", sa.Float, nullable=True),
        sa.Column("rate_source", sa.String(50), nullable=True),
        sa.Column("gross_wages", sa.Float, default=0.0),
        sa.Column("epf_employee", sa.Float, default=0.0),
        sa.Column("eps_employer", sa.Float, default=0.0),
        sa.Column("epf_employer", sa.Float, default=0.0),
        sa.Column("epf_admin", sa.Float, default=0.0),
        sa.Column("edli_admin", sa.Float, default=0.0),
        sa.Column("esic_employee", sa.Float, default=0.0),
        sa.Column("esic_employer", sa.Float, default=0.0),
        sa.Column("tds_192", sa.Float, default=0.0),
        sa.Column("professional_tax", sa.Float, default=0.0),
        sa.Column("labour_cess", sa.Float, default=0.0),
        sa.Column("union_subscription", sa.Float, default=0.0),
        sa.Column("advance_deduction", sa.Float, default=0.0),
        sa.Column("bonus", sa.Float, default=0.0),
        sa.Column("allowances", sa.Float, default=0.0),
        sa.Column("net_pay", sa.Float, default=0.0),
        sa.Column("min_wage_floor", sa.Float, nullable=True),
        sa.Column("min_wage_state", sa.String(50), nullable=True),
        sa.Column("min_wage_grade", sa.String(20), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "statutory_filings",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("employer_id", CHAR(36), sa.ForeignKey("principal_employers.id"), nullable=False),
        sa.Column("filing_type", sa.String(20), nullable=False),
        sa.Column("filing_subtype", sa.String(50), nullable=True),
        sa.Column("period_month", sa.Integer, nullable=False),
        sa.Column("period_year", sa.Integer, nullable=False),
        sa.Column("status", sa.String(20), default="draft"),
        sa.Column("submitted_at", sa.DateTime, nullable=True),
        sa.Column("reference_number", sa.String(100), nullable=True),
        sa.Column("total_amount", sa.Float, default=0.0),
        sa.Column("worker_count", sa.Integer, default=0),
        sa.Column("due_date", sa.DateTime, nullable=True),
        sa.Column("filed_by", CHAR(36), nullable=True),
        sa.Column("error_log", sa.Text, nullable=True),
        sa.Column("response_data", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "compliance_flags",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=True),
        sa.Column("contractor_id", CHAR(36), sa.ForeignKey("contractors.id"), nullable=True),
        sa.Column("employer_id", CHAR(36), sa.ForeignKey("principal_employers.id"), nullable=True),
        sa.Column("flag_type", sa.String(50), nullable=False),
        sa.Column("severity", sa.String(20), default="medium"),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("status", sa.String(20), default="open"),
        sa.Column("resolved_at", sa.DateTime, nullable=True),
        sa.Column("resolved_by", CHAR(36), nullable=True),
        sa.Column("resolution_notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "minimum_wage_floors",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("state", sa.String(50), nullable=False),
        sa.Column("skill_grade", sa.String(20), nullable=False),
        sa.Column("industry", sa.String(100), nullable=False),
        sa.Column("zone", sa.String(10), nullable=True),
        sa.Column("basic_wage", sa.Float, nullable=False),
        sa.Column("vda", sa.Float, default=0.0),
        sa.Column("effective_from", sa.DateTime, nullable=False),
        sa.Column("effective_to", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "config_settings",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("key", sa.String(100), unique=True, nullable=False),
        sa.Column("value", sa.String(500), nullable=False),
        sa.Column("description", sa.String(255), nullable=True),
        sa.Column("effective_from", sa.DateTime, nullable=False),
        sa.Column("effective_to", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "consent_records",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("data_type", sa.String(32), nullable=False),
        sa.Column("purpose", sa.String(64), nullable=False),
        sa.Column("granted", sa.Integer, default=0),
        sa.Column("granted_at", sa.DateTime, nullable=True),
        sa.Column("revoked_at", sa.DateTime, nullable=True),
        sa.Column("channel", sa.String(16), nullable=False),
        sa.Column("language", sa.String(8), nullable=False),
        sa.Column("consent_version", sa.String(16), nullable=False),
        sa.Column("device_fingerprint", sa.String(64), nullable=True),
        sa.Column("ip_address", sa.String(45), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "grievances",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("worker_id", CHAR(36), sa.ForeignKey("workers.id"), nullable=False),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("description", sa.Text, nullable=False),
        sa.Column("attachment_urls", sa.Text, nullable=True),
        sa.Column("is_anonymous", sa.Integer, default=0),
        sa.Column("tracking_id", sa.String(20), unique=True, nullable=False),
        sa.Column("current_stage", sa.String(20), default="contractor"),
        sa.Column("status", sa.String(20), default="open"),
        sa.Column("assigned_to", CHAR(36), nullable=True),
        sa.Column("stage_deadline", sa.DateTime, nullable=True),
        sa.Column("resolved_at", sa.DateTime, nullable=True),
        sa.Column("resolution_notes", sa.Text, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "grievance_stages",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("grievance_id", CHAR(36), sa.ForeignKey("grievances.id"), nullable=False),
        sa.Column("stage_name", sa.String(20), nullable=False),
        sa.Column("assigned_to", CHAR(36), nullable=True),
        sa.Column("deadline", sa.DateTime, nullable=True),
        sa.Column("status", sa.String(20), default="pending"),
        sa.Column("entered_at", sa.DateTime, nullable=False),
        sa.Column("resolved_at", sa.DateTime, nullable=True),
        sa.Column("resolution", sa.Text, nullable=True),
        sa.Column("escalated_by", sa.String(50), default="system"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "incidents",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("site_id", CHAR(36), sa.ForeignKey("sites.id"), nullable=False),
        sa.Column("reported_by", CHAR(36), sa.ForeignKey("workers.id"), nullable=True),
        sa.Column("category", sa.String(50), nullable=False),
        sa.Column("severity", sa.String(20), default="minor"),
        sa.Column("description", sa.Text, nullable=True),
        sa.Column("photo_urls", sa.Text, nullable=True),
        sa.Column("latitude", sa.String(20), nullable=True),
        sa.Column("longitude", sa.String(20), nullable=True),
        sa.Column("incident_datetime", sa.DateTime, nullable=False),
        sa.Column("is_emergency", sa.Integer, default=0),
        sa.Column("status", sa.String(20), default="reported"),
        sa.Column("reported_to_p1_at", sa.DateTime, nullable=True),
        sa.Column("reported_to_p4_at", sa.DateTime, nullable=True),
        sa.Column("safety_officer_assigned", CHAR(36), nullable=True),
        sa.Column("root_cause", sa.Text, nullable=True),
        sa.Column("corrective_actions", sa.Text, nullable=True),
        sa.Column("preventive_measures", sa.Text, nullable=True),
        sa.Column("investigation_deadline", sa.DateTime, nullable=True),
        sa.Column("investigation_completed_at", sa.DateTime, nullable=True),
        sa.Column("insurance_claim_filed", sa.Integer, default=0),
        sa.Column("insurance_claim_id", sa.String(100), nullable=True),
        sa.Column("insurance_claim_status", sa.String(20), nullable=True),
        sa.Column("insurance_filed_at", sa.DateTime, nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )

    op.create_table(
        "audit_logs",
        sa.Column("id", CHAR(36), primary_key=True),
        sa.Column("shard_id", sa.Integer, nullable=False),
        sa.Column("sequence_id", sa.BigInteger, nullable=False),
        sa.Column("entry_hash", sa.String(64), nullable=False),
        sa.Column("prev_hash", sa.String(64), nullable=True),
        sa.Column("server_timestamp", sa.DateTime(timezone=True), nullable=False),
        sa.Column("actor_id", CHAR(36), nullable=False),
        sa.Column("action_type", sa.String(32), nullable=False),
        sa.Column("entity_type", sa.String(32), nullable=False),
        sa.Column("entity_id", CHAR(36), nullable=True),
        sa.Column("before_state", JSON, nullable=True),
        sa.Column("after_state", JSON, nullable=True),
        sa.Column("metadata", JSON, nullable=True),
    )


def downgrade() -> None:
    op.drop_table("audit_logs")
    op.drop_table("incidents")
    op.drop_table("grievance_stages")
    op.drop_table("grievances")
    op.drop_table("consent_records")
    op.drop_table("config_settings")
    op.drop_table("minimum_wage_floors")
    op.drop_table("compliance_flags")
    op.drop_table("statutory_filings")
    op.drop_table("wage_run_lines")
    op.drop_table("wage_runs")
    op.drop_table("shifts")
    op.drop_table("worker_contractor_links")
    op.drop_table("workers")
    op.drop_table("site_staff")
    op.drop_table("site_contractors")
    op.drop_table("sites")
    op.drop_table("contractors")
    op.drop_table("principal_employers")
    op.drop_table("role_permissions")
    op.drop_table("user_roles")
    op.drop_table("permissions")
    op.drop_table("roles")
    op.drop_table("users")
