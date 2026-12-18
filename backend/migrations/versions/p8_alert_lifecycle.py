"""Preserve old alerts; add investigation and event idempotency metadata."""

import sqlalchemy as sa
from alembic import op

revision = "p8_alert_lifecycle"
down_revision = "p8_notifications"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("alerts", sa.Column("investigator_id", sa.Uuid(), nullable=True))
    op.create_foreign_key(
        "fk_alerts_investigator_id_users",
        "alerts",
        "users",
        ["investigator_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.add_column("alerts", sa.Column("investigated_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("alerts", sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("alert_events", sa.Column("source_key", sa.String(80), nullable=True))
    op.create_unique_constraint(
        "uq_alert_event_source", "alert_events", ["workspace_id", "alert_id", "source_key"]
    )


def downgrade():
    op.drop_constraint("uq_alert_event_source", "alert_events", type_="unique")
    op.drop_column("alert_events", "source_key")
    op.drop_column("alerts", "resolved_at")
    op.drop_column("alerts", "investigated_at")
    op.drop_constraint("fk_alerts_investigator_id_users", "alerts", type_="foreignkey")
    op.drop_column("alerts", "investigator_id")
