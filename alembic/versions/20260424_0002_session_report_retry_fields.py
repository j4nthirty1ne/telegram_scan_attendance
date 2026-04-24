"""add session report retry fields

Revision ID: 20260424_0002
Revises: 20260424_0001
Create Date: 2026-04-24 00:00:02
"""

from alembic import op
import sqlalchemy as sa

# revision identifiers, used by Alembic.
revision = "20260424_0002"
down_revision = "20260424_0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("sessions", sa.Column("report_sent_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "sessions",
        sa.Column("report_attempt_count", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )
    op.add_column("sessions", sa.Column("report_last_attempt_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("sessions", sa.Column("report_last_error", sa.Text(), nullable=True))
    op.add_column("sessions", sa.Column("report_next_retry_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column(
        "sessions",
        sa.Column("report_last_notified_attempt", sa.Integer(), nullable=False, server_default=sa.text("0")),
    )


def downgrade() -> None:
    op.drop_column("sessions", "report_last_notified_attempt")
    op.drop_column("sessions", "report_next_retry_at")
    op.drop_column("sessions", "report_last_error")
    op.drop_column("sessions", "report_last_attempt_at")
    op.drop_column("sessions", "report_attempt_count")
    op.drop_column("sessions", "report_sent_at")

