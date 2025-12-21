"""init core tables

Revision ID: 0001_init
Revises:
Create Date: 2025-12-21
"""

from __future__ import annotations

import sqlalchemy as sa
from alembic import op


revision = "0001_init"
down_revision = None
branch_labels = None
depends_on = None


grade_level_enum = sa.Enum("junior", "senior", name="grade_level_enum")
grade_eligibility_enum = sa.Enum("junior", "senior", "both", "unknown", name="grade_eligibility_enum")
application_status_enum = sa.Enum("prepared", "submitted", name="application_status_enum")


def upgrade() -> None:
    op.create_table(
        "users",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("password_hash", sa.String(length=255), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_users_email", "users", ["email"], unique=True)

    op.create_table(
        "students",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column("user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="CASCADE"), nullable=False),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("email", sa.String(length=320), nullable=False),
        sa.Column("grade_level", grade_level_enum, nullable=False),
        sa.Column("gpa_weighted", sa.Float(), nullable=True),
        sa.Column("sat_score", sa.Integer(), nullable=True),
        sa.Column("intended_majors", sa.JSON(), nullable=False),
        sa.Column("state", sa.String(length=2), nullable=True),
        sa.Column("income_optional", sa.Integer(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_students_user_id", "students", ["user_id"], unique=True)
    op.create_index("ix_students_email", "students", ["email"], unique=True)

    op.create_table(
        "scholarships",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column("name", sa.String(length=500), nullable=False),
        sa.Column("sponsor", sa.String(length=255), nullable=True),
        sa.Column("deadline", sa.Date(), nullable=True),
        sa.Column("award_amount", sa.Integer(), nullable=True),
        sa.Column("grade_eligibility", grade_eligibility_enum, nullable=False, server_default="unknown"),
        sa.Column("grade_eligibility_missing", sa.Boolean(), nullable=False, server_default=sa.text("true")),
        sa.Column("states_allowed", sa.JSON(), nullable=False),
        sa.Column("majors_allowed", sa.JSON(), nullable=False),
        sa.Column("merit_based", sa.Boolean(), nullable=True),
        sa.Column("need_based", sa.Boolean(), nullable=True),
        sa.Column("test_optional", sa.Boolean(), nullable=True),
        sa.Column("test_required", sa.Boolean(), nullable=True),
        sa.Column("source_url", sa.Text(), nullable=False),
        sa.Column("source_domain", sa.String(length=255), nullable=True),
        sa.Column("last_verified", sa.Date(), nullable=True),
        sa.Column("hash_fingerprint", sa.String(length=64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_scholarships_name", "scholarships", ["name"], unique=False)
    op.create_index("ix_scholarships_sponsor", "scholarships", ["sponsor"], unique=False)
    op.create_index("ix_scholarships_deadline", "scholarships", ["deadline"], unique=False)
    op.create_index("ix_scholarships_award_amount", "scholarships", ["award_amount"], unique=False)
    op.create_index("ix_scholarships_source_url", "scholarships", ["source_url"], unique=False)
    op.create_index("ix_scholarships_source_domain", "scholarships", ["source_domain"], unique=False)
    op.create_index("ix_scholarships_last_verified", "scholarships", ["last_verified"], unique=False)
    op.create_index("ix_scholarships_hash_fingerprint", "scholarships", ["hash_fingerprint"], unique=True)

    op.create_table(
        "applications",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column("student_id", sa.Uuid(), sa.ForeignKey("students.id", ondelete="CASCADE"), nullable=False),
        sa.Column("scholarship_id", sa.Uuid(), sa.ForeignKey("scholarships.id", ondelete="CASCADE"), nullable=False),
        sa.Column("status", application_status_enum, nullable=False, server_default="prepared"),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("proof_url", sa.String(length=2048), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
    )
    op.create_index("ix_applications_student_id", "applications", ["student_id"], unique=False)
    op.create_index("ix_applications_scholarship_id", "applications", ["scholarship_id"], unique=False)
    op.create_index("ix_applications_status", "applications", ["status"], unique=False)

    op.create_table(
        "audit_logs",
        sa.Column("id", sa.Uuid(), primary_key=True, nullable=False),
        sa.Column("application_id", sa.Uuid(), sa.ForeignKey("applications.id", ondelete="CASCADE"), nullable=False),
        sa.Column("actor_user_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="SET NULL"), nullable=True),
        sa.Column("action", sa.String(length=255), nullable=False),
        sa.Column("timestamp", sa.DateTime(timezone=True), server_default=sa.text("CURRENT_TIMESTAMP"), nullable=False),
        sa.Column("details", sa.JSON(), nullable=False),
    )
    op.create_index("ix_audit_logs_application_id", "audit_logs", ["application_id"], unique=False)
    op.create_index("ix_audit_logs_action", "audit_logs", ["action"], unique=False)


def downgrade() -> None:
    op.drop_index("ix_audit_logs_action", table_name="audit_logs")
    op.drop_index("ix_audit_logs_application_id", table_name="audit_logs")
    op.drop_table("audit_logs")

    op.drop_index("ix_applications_status", table_name="applications")
    op.drop_index("ix_applications_scholarship_id", table_name="applications")
    op.drop_index("ix_applications_student_id", table_name="applications")
    op.drop_table("applications")

    op.drop_index("ix_scholarships_hash_fingerprint", table_name="scholarships")
    op.drop_index("ix_scholarships_last_verified", table_name="scholarships")
    op.drop_index("ix_scholarships_source_domain", table_name="scholarships")
    op.drop_index("ix_scholarships_source_url", table_name="scholarships")
    op.drop_index("ix_scholarships_award_amount", table_name="scholarships")
    op.drop_index("ix_scholarships_deadline", table_name="scholarships")
    op.drop_index("ix_scholarships_sponsor", table_name="scholarships")
    op.drop_index("ix_scholarships_name", table_name="scholarships")
    op.drop_table("scholarships")

    op.drop_index("ix_students_email", table_name="students")
    op.drop_index("ix_students_user_id", table_name="students")
    op.drop_table("students")

    op.drop_index("ix_users_email", table_name="users")
    op.drop_table("users")

    # Enums (Postgres only; safe to attempt)
    for enum_type in (application_status_enum, grade_eligibility_enum, grade_level_enum):
        try:
            enum_type.drop(op.get_bind(), checkfirst=True)
        except Exception:
            pass
