"""Fleet lookup and aggregate indexes; preserves all rows."""

from alembic import op

revision = "p7_fleet_indexes"
down_revision = "d0d70b56f617"
branch_labels = None
depends_on = None

INDEXES = [
    ("ix_assets_workspace_name_id", "assets", ["workspace_id", "name", "id"]),
    ("ix_assets_workspace_created_id", "assets", ["workspace_id", "created_at", "id"]),
    (
        "ix_snapshots_workspace_asset_created",
        "twin_snapshots",
        ["workspace_id", "asset_id", "created_at"],
    ),
    ("ix_alerts_workspace_state_asset", "alerts", ["workspace_id", "state", "asset_id"]),
    ("ix_orders_workspace_status_asset", "work_orders", ["workspace_id", "status", "asset_id"]),
    (
        "ix_telemetry_workspace_sensor_time",
        "telemetry",
        ["workspace_id", "sensor_id", "event_time"],
    ),
]


def upgrade():
    for name, table, columns in INDEXES:
        op.create_index(name, table, columns)


def downgrade():
    for name, table, _ in reversed(INDEXES):
        op.drop_index(name, table_name=table)
