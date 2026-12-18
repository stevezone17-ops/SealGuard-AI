"""Frozen initial recommendation schema; never import evolving application metadata."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "p8_recommendations"
down_revision = "p8_diagnostics"
branch_labels = None
depends_on = None


def base():
    return [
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
    ]


def upgrade():
    op.create_table(
        "recommendations",
        *base(),
        sa.Column("asset_id", sa.Uuid(), nullable=False),
        sa.Column("diagnostic_id", sa.Uuid(), nullable=False),
        sa.Column("result", JSONB(), nullable=False),
        sa.Column("state", sa.String(24), server_default="pending", nullable=False),
        sa.Column("work_order_id", sa.Uuid(), nullable=True),
        sa.UniqueConstraint("workspace_id", "id"),
        sa.ForeignKeyConstraint(
            ["workspace_id", "asset_id"],
            ["assets.workspace_id", "assets.id"],
            name="fk_scope_assets_asset_id",
        ),
        sa.ForeignKeyConstraint(
            ["workspace_id", "diagnostic_id"],
            ["diagnostics.workspace_id", "diagnostics.id"],
            name="fk_scope_diagnostics_diagnostic_id",
        ),
        sa.ForeignKeyConstraint(
            ["workspace_id", "work_order_id"],
            ["work_orders.workspace_id", "work_orders.id"],
            name="fk_scope_work_orders_work_order_id",
        ),
        sa.UniqueConstraint("workspace_id", "diagnostic_id", name="uq_recommendation_source"),
    )
    op.create_table(
        "recommendation_events",
        *base(),
        sa.Column("recommendation_id", sa.Uuid(), nullable=False),
        sa.Column(
            "actor_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("action", sa.String(24), nullable=False),
        sa.Column("notes", sa.String(4000), nullable=False),
        sa.UniqueConstraint("workspace_id", "id"),
        sa.ForeignKeyConstraint(
            ["workspace_id", "recommendation_id"],
            ["recommendations.workspace_id", "recommendations.id"],
            name="fk_scope_recommendations_recommendation_id",
        ),
    )


def downgrade():
    op.drop_table("recommendation_events")
    op.drop_table("recommendations")
