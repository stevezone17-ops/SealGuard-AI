"""Persistent recipient-scoped in-app notifications."""

from alembic import op

from app.core.schema import notifications

revision = "p8_notifications"
down_revision = "p8_recommendations"
branch_labels = None
depends_on = None


def upgrade():
    notifications.create(op.get_bind())


def downgrade():
    op.drop_table("notifications")
