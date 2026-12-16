"""Add recommendations and append-only reviews."""

from alembic import op

from app.core.schema import recommendation_events, recommendations

revision = "p8_recommendations"
down_revision = "p8_diagnostics"
branch_labels = None
depends_on = None


def upgrade():
    recommendations.create(op.get_bind())
    recommendation_events.create(op.get_bind())


def downgrade():
    op.drop_table("recommendation_events")
    op.drop_table("recommendations")
