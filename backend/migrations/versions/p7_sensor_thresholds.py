"""Version operational chart thresholds separately from frozen research models."""

import sqlalchemy as sa
from alembic import op

revision = "p7_sensor_thresholds"
down_revision = "p7_maintenance_workflow"
branch_labels = None
depends_on = None


def upgrade():
    op.create_table(
        "sensor_thresholds",
        sa.Column("id", sa.Uuid(), primary_key=True),
        sa.Column(
            "workspace_id",
            sa.Uuid(),
            sa.ForeignKey("workspaces.id", ondelete="RESTRICT"),
            nullable=False,
        ),
        sa.Column(
            "created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False
        ),
        sa.Column("asset_id", sa.Uuid(), nullable=False),
        sa.Column("sensor_id", sa.Uuid(), nullable=False),
        sa.Column(
            "actor_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("lower_bound", sa.Double(), nullable=True),
        sa.Column("upper_bound", sa.Double(), nullable=True),
        sa.Column("unit", sa.String(24), nullable=False),
        sa.Column("source_note", sa.String(240), nullable=False),
        sa.UniqueConstraint("workspace_id", "id"),
        sa.ForeignKeyConstraint(
            ["workspace_id", "asset_id", "sensor_id"],
            ["sensors.workspace_id", "sensors.asset_id", "sensors.id"],
            name="fk_threshold_sensor_scope",
        ),
        sa.CheckConstraint(
            "lower_bound IS NULL OR upper_bound IS NULL OR lower_bound < upper_bound",
            name=op.f("ck_sensor_thresholds_bounds"),
        ),
    )
    op.create_index(
        "ix_threshold_sensor_time", "sensor_thresholds", ["workspace_id", "sensor_id", "created_at"]
    )


def downgrade():
    op.drop_table("sensor_thresholds")
