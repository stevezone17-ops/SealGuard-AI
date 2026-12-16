"""Add operational maintenance fields without replacing existing records."""

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects.postgresql import JSONB

revision = "p7_maintenance_workflow"
down_revision = "p7_fleet_indexes"
branch_labels = None
depends_on = None


def upgrade():
    for column in (
        sa.Column("assignee_id", sa.Uuid(), nullable=True),
        sa.Column("priority", sa.String(16), nullable=False, server_default="normal"),
        sa.Column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("due_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("notes", sa.Text(), nullable=False, server_default=""),
        sa.Column("completion_information", sa.Text(), nullable=False, server_default=""),
        sa.Column("completed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("completed_by", sa.Uuid(), nullable=True),
    ):
        op.add_column("work_orders", column)
    op.create_foreign_key(
        "fk_work_orders_assignee_id_users",
        "work_orders",
        "users",
        ["assignee_id"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_foreign_key(
        "fk_work_orders_completed_by_users",
        "work_orders",
        "users",
        ["completed_by"],
        ["id"],
        ondelete="RESTRICT",
    )
    op.create_check_constraint(
        op.f("ck_work_orders_schedule"),
        "work_orders",
        "scheduled_at IS NULL OR due_at IS NULL OR scheduled_at <= due_at",
    )
    op.create_table(
        "work_order_activity",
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
        sa.Column("order_id", sa.Uuid(), nullable=False),
        sa.Column(
            "actor_id", sa.Uuid(), sa.ForeignKey("users.id", ondelete="RESTRICT"), nullable=False
        ),
        sa.Column("action", sa.String(32), nullable=False),
        sa.Column("details", JSONB(), nullable=False),
        sa.UniqueConstraint("workspace_id", "id"),
        sa.ForeignKeyConstraint(
            ["workspace_id", "order_id"],
            ["work_orders.workspace_id", "work_orders.id"],
            name="fk_scope_work_orders_order_id",
        ),
    )
    op.create_index(
        "ix_work_order_activity_order",
        "work_order_activity",
        ["workspace_id", "order_id", "created_at"],
    )
    op.create_index(
        "ix_work_orders_assignee_due", "work_orders", ["workspace_id", "assignee_id", "due_at"]
    )


def downgrade():
    op.drop_index("ix_work_orders_assignee_due", table_name="work_orders")
    op.drop_table("work_order_activity")
    op.drop_constraint(op.f("ck_work_orders_schedule"), "work_orders", type_="check")
    op.drop_constraint("fk_work_orders_assignee_id_users", "work_orders", type_="foreignkey")
    op.drop_constraint("fk_work_orders_completed_by_users", "work_orders", type_="foreignkey")
    for name in (
        "completed_by",
        "completed_at",
        "completion_information",
        "notes",
        "due_at",
        "scheduled_at",
        "priority",
        "assignee_id",
    ):
        op.drop_column("work_orders", name)
