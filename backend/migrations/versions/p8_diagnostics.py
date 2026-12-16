"""Append diagnostic records, preserving previous histories."""

from alembic import op

from app.core.schema import diagnostics

revision = "p8_diagnostics"
down_revision = "p8_explanations"
branch_labels = None
depends_on = None


def upgrade():
    diagnostics.create(op.get_bind())


def downgrade():
    op.drop_table("diagnostics")
