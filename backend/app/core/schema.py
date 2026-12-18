"""Relational application schema with composite workspace ownership."""

import uuid

import sqlalchemy as sa
from sqlalchemy.dialects.postgresql import JSONB

metadata = sa.MetaData(
    naming_convention={
        "ix": "ix_%(table_name)s_%(column_0_name)s",
        "uq": "uq_%(table_name)s_%(column_0_name)s",
        "ck": "ck_%(table_name)s_%(constraint_name)s",
        "fk": "fk_%(table_name)s_%(column_0_name)s_%(referred_table_name)s",
        "pk": "pk_%(table_name)s",
    }
)


def column(name, type_, *constraints, **kwargs):
    return sa.Column(name, type_, *constraints, nullable=kwargs.pop("nullable", False), **kwargs)


def identity():
    return column("id", sa.Uuid, primary_key=True, default=uuid.uuid4)


def timestamp(name="created_at"):
    return column(name, sa.DateTime(timezone=True), server_default=sa.func.now())


def label(name, size=128):
    return column(name, sa.String(size))


def reference(name, table, nullable=False, ondelete="RESTRICT"):
    return column(name, sa.Uuid, sa.ForeignKey(f"{table}.id", ondelete=ondelete), nullable=nullable)


def owned(name, *fields):
    return sa.Table(
        name,
        metadata,
        identity(),
        reference("workspace_id", "workspaces"),
        timestamp(),
        *fields,
        sa.UniqueConstraint("workspace_id", "id"),
    )


def scoped(field, target):
    return sa.ForeignKeyConstraint(
        ["workspace_id", field],
        [f"{target}.workspace_id", f"{target}.id"],
        name=f"fk_scope_{target}_{field}",
    )


users = sa.Table(
    "users",
    metadata,
    identity(),
    label("email", 254),
    label("password_hash", 255),
    column("display_name", sa.String(100), server_default=""),
    column("active", sa.Boolean, server_default=sa.true()),
    timestamp(),
    sa.UniqueConstraint("email"),
)
workspaces = sa.Table("workspaces", metadata, identity(), label("name"), timestamp())
roles = sa.Table("roles", metadata, column("name", sa.String(32), primary_key=True))
permissions = sa.Table("permissions", metadata, column("name", sa.String(64), primary_key=True))
role_permissions = sa.Table(
    "role_permissions",
    metadata,
    column("role", sa.String(32), sa.ForeignKey("roles.name"), primary_key=True),
    column("permission", sa.String(64), sa.ForeignKey("permissions.name"), primary_key=True),
)
memberships = owned(
    "memberships",
    reference("user_id", "users"),
    column("role", sa.String(32), sa.ForeignKey("roles.name")),
    sa.UniqueConstraint("workspace_id", "user_id", name="uq_memberships_workspace_user"),
)
sessions = sa.Table(
    "sessions",
    metadata,
    identity(),
    reference("user_id", "users", ondelete="CASCADE"),
    label("token_digest", 64),
    timestamp(),
    column("expires_at", sa.DateTime(timezone=True)),
    sa.UniqueConstraint("token_digest"),
)
invitations = owned(
    "workspace_invitations",
    label("email", 254),
    label("token_digest", 64),
    column("role", sa.String(32), sa.ForeignKey("roles.name")),
    column("expires_at", sa.DateTime(timezone=True)),
    sa.UniqueConstraint("workspace_id", "email", name="uq_invitation_email"),
)
facilities = owned("facilities", label("name"))
lines = owned(
    "production_lines",
    column("facility_id", sa.Uuid),
    label("name"),
    scoped("facility_id", "facilities"),
)
assets = owned(
    "assets",
    column("line_id", sa.Uuid, nullable=True),
    label("external_id", 80),
    label("name"),
    scoped("line_id", "production_lines"),
    sa.UniqueConstraint("workspace_id", "external_id", name="uq_assets_workspace_code"),
)
components = owned(
    "components", column("asset_id", sa.Uuid), label("name"), scoped("asset_id", "assets")
)
sensors = owned(
    "sensors",
    column("asset_id", sa.Uuid),
    label("code", 64),
    label("unit", 24),
    scoped("asset_id", "assets"),
    sa.UniqueConstraint("workspace_id", "asset_id", "code", name="uq_sensor_asset_code"),
    sa.UniqueConstraint("workspace_id", "asset_id", "id", name="uq_sensor_asset_id"),
)
runs = owned(
    "simulation_runs",
    label("external_id", 64),
    label("provenance", 40),
    sa.UniqueConstraint("workspace_id", "external_id", name="uq_run_workspace_code"),
)
sensor_thresholds = owned(
    "sensor_thresholds",
    column("asset_id", sa.Uuid),
    column("sensor_id", sa.Uuid),
    reference("actor_id", "users"),
    column("lower_bound", sa.Double, nullable=True),
    column("upper_bound", sa.Double, nullable=True),
    label("unit", 24),
    label("source_note", 240),
    sa.ForeignKeyConstraint(
        ["workspace_id", "asset_id", "sensor_id"],
        ["sensors.workspace_id", "sensors.asset_id", "sensors.id"],
        name="fk_threshold_sensor_scope",
    ),
    sa.CheckConstraint(
        "lower_bound IS NULL OR upper_bound IS NULL OR lower_bound < upper_bound", name="bounds"
    ),
)
sa.Index(
    "ix_threshold_sensor_time",
    sensor_thresholds.c.workspace_id,
    sensor_thresholds.c.sensor_id,
    sensor_thresholds.c.created_at,
)
telemetry = owned(
    "telemetry",
    column("asset_id", sa.Uuid),
    column("sensor_id", sa.Uuid),
    column("run_id", sa.Uuid),
    column("sequence", sa.BigInteger),
    column("event_time", sa.DateTime(timezone=True)),
    timestamp("ingested_at"),
    label("unit", 24),
    label("quality", 20),
    label("provenance", 40),
    column("value", sa.Double, nullable=True),
    column("sample_hz", sa.Double),
    scoped("asset_id", "assets"),
    scoped("run_id", "simulation_runs"),
    sa.ForeignKeyConstraint(
        ["workspace_id", "asset_id", "sensor_id"],
        ["sensors.workspace_id", "sensors.asset_id", "sensors.id"],
    ),
    sa.UniqueConstraint(
        "workspace_id", "run_id", "sensor_id", "sequence", name="uq_telemetry_event"
    ),
    sa.CheckConstraint("sequence >= 0 AND sample_hz > 0", name="measurement_bounds"),
    sa.CheckConstraint(
        "(quality = 'missing' AND value IS NULL) OR (quality = 'observed' AND value IS NOT NULL)",
        name="quality_value",
    ),
    sa.Index(
        "ix_telemetry_asset_sensor_time", "workspace_id", "asset_id", "sensor_id", "event_time"
    ),
)
snapshots = owned(
    "twin_snapshots",
    column("asset_id", sa.Uuid),
    column("snapshot", JSONB),
    scoped("asset_id", "assets"),
)
alerts = owned(
    "alerts",
    column("asset_id", sa.Uuid),
    label("rule", 64),
    label("state", 24),
    column("evidence", JSONB),
    scoped("asset_id", "assets"),
)
alert_events = owned(
    "alert_events",
    column("alert_id", sa.Uuid),
    label("action", 24),
    column("details", JSONB),
    scoped("alert_id", "alerts"),
)
work_orders = owned(
    "work_orders",
    column("asset_id", sa.Uuid),
    label("title", 240),
    label("status", 24),
    reference("assignee_id", "users", nullable=True),
    column("priority", sa.String(16), server_default="normal"),
    column("scheduled_at", sa.DateTime(timezone=True), nullable=True),
    column("due_at", sa.DateTime(timezone=True), nullable=True),
    column("notes", sa.Text, server_default=""),
    column("completion_information", sa.Text, server_default=""),
    column("completed_at", sa.DateTime(timezone=True), nullable=True),
    reference("completed_by", "users", nullable=True),
    sa.CheckConstraint(
        "scheduled_at IS NULL OR due_at IS NULL OR scheduled_at <= due_at", name="schedule"
    ),
    scoped("asset_id", "assets"),
)
work_order_activity = owned(
    "work_order_activity",
    column("order_id", sa.Uuid),
    reference("actor_id", "users"),
    label("action", 32),
    column("details", JSONB),
    scoped("order_id", "work_orders"),
)
sa.Index(
    "ix_work_order_activity_order",
    work_order_activity.c.workspace_id,
    work_order_activity.c.order_id,
    work_order_activity.c.created_at,
)
sa.Index(
    "ix_work_orders_assignee_due",
    work_orders.c.workspace_id,
    work_orders.c.assignee_id,
    work_orders.c.due_at,
)
inspections = owned(
    "inspections",
    column("asset_id", sa.Uuid, nullable=True),
    label("kind", 32),
    scoped("asset_id", "assets"),
)
models = owned(
    "model_metadata",
    label("artifact_key", 128),
    label("digest", 64),
    column("metadata", JSONB),
    sa.UniqueConstraint("workspace_id", "artifact_key", "digest", name="uq_model_artifact"),
)
predictions = owned(
    "predictions",
    column("inspection_id", sa.Uuid),
    column("model_id", sa.Uuid),
    column("result", JSONB),
    scoped("inspection_id", "inspections"),
    scoped("model_id", "model_metadata"),
)
visual = owned(
    "visual_inspections",
    column("inspection_id", sa.Uuid),
    column("model_id", sa.Uuid),
    column("result", JSONB),
    scoped("inspection_id", "inspections"),
    scoped("model_id", "model_metadata"),
)
jobs = owned(
    "jobs",
    label("kind", 32),
    label("state", 24),
    column("payload", JSONB),
    reference("actor_id", "users", nullable=True),
    label("idempotency_key", 64),
    column("result", JSONB, nullable=True),
    timestamp("available_at"),
    sa.UniqueConstraint("workspace_id", "actor_id", "idempotency_key", name="uq_job_key"),
    column("attempts", sa.Integer, server_default="0"),
    column("lease_until", sa.DateTime(timezone=True), nullable=True),
    sa.Index("ix_jobs_claim", "state", "lease_until", "created_at"),
)
audit = owned(
    "audit_events",
    reference("actor_id", "users", nullable=True),
    label("action", 80),
    column("details", JSONB),
)

sa.Index("ix_assets_workspace_name_id", assets.c.workspace_id, assets.c.name, assets.c.id)
sa.Index("ix_assets_workspace_created_id", assets.c.workspace_id, assets.c.created_at, assets.c.id)
sa.Index(
    "ix_snapshots_workspace_asset_created",
    snapshots.c.workspace_id,
    snapshots.c.asset_id,
    snapshots.c.created_at,
)
sa.Index(
    "ix_alerts_workspace_state_asset", alerts.c.workspace_id, alerts.c.state, alerts.c.asset_id
)
sa.Index(
    "ix_orders_workspace_status_asset",
    work_orders.c.workspace_id,
    work_orders.c.status,
    work_orders.c.asset_id,
)
sa.Index(
    "ix_telemetry_workspace_sensor_time",
    telemetry.c.workspace_id,
    telemetry.c.sensor_id,
    telemetry.c.event_time,
)

explanations = owned(
    "explanations",
    column("prediction_id", sa.Uuid),
    label("method_version", 40),
    column("result", JSONB),
    scoped("prediction_id", "predictions"),
    sa.UniqueConstraint(
        "workspace_id", "prediction_id", "method_version", name="uq_explanation_version"
    ),
)
sa.Index("ix_explanations_workspace_time", explanations.c.workspace_id, explanations.c.created_at)

diagnostics = owned(
    "diagnostics",
    column("asset_id", sa.Uuid),
    column("result", JSONB),
    scoped("asset_id", "assets"),
)
sa.Index(
    "ix_diagnostics_asset_time",
    diagnostics.c.workspace_id,
    diagnostics.c.asset_id,
    diagnostics.c.created_at,
)

recommendations = owned(
    "recommendations",
    column("asset_id", sa.Uuid),
    column("diagnostic_id", sa.Uuid, nullable=True),
    column("result", JSONB),
    column("state", sa.String(24), server_default="pending"),
    column("work_order_id", sa.Uuid, nullable=True),
    scoped("asset_id", "assets"),
    scoped("diagnostic_id", "diagnostics"),
    scoped("work_order_id", "work_orders"),
    sa.UniqueConstraint("workspace_id", "diagnostic_id", name="uq_recommendation_source"),
)
recommendation_events = owned(
    "recommendation_events",
    column("recommendation_id", sa.Uuid),
    reference("actor_id", "users"),
    label("action", 24),
    column("notes", sa.String(4000)),
    scoped("recommendation_id", "recommendations"),
)

notifications = owned(
    "notifications",
    reference("recipient_id", "users"),
    column("recommendation_id", sa.Uuid),
    label("message", 240),
    column("read", sa.Boolean, server_default=sa.false()),
    scoped("recommendation_id", "recommendations"),
    sa.UniqueConstraint(
        "workspace_id", "recipient_id", "recommendation_id", name="uq_notification_recipient"
    ),
)

# Nullable additions preserve pre-existing incident rows.
alerts.append_column(reference("investigator_id", "users", nullable=True))
alerts.append_column(column("investigated_at", sa.DateTime(timezone=True), nullable=True))
alerts.append_column(column("resolved_at", sa.DateTime(timezone=True), nullable=True))
alert_events.append_column(column("source_key", sa.String(80), nullable=True))
alert_events.append_constraint(
    sa.UniqueConstraint("workspace_id", "alert_id", "source_key", name="uq_alert_event_source")
)

recommendations.append_column(column("source_key", sa.String(64), nullable=True))
recommendations.append_constraint(
    sa.UniqueConstraint("workspace_id", "source_key", name="uq_recommendation_evidence")
)
