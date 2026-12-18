"""Add scoped explanation cache without rewriting historical predictions."""

from alembic import op

from app.core.schema import explanations

revision = "p8_explanations"
down_revision = "p7_sensor_thresholds"
branch_labels = None
depends_on = None


def upgrade():
    explanations.create(op.get_bind())


def downgrade():
    op.drop_table("explanations")
