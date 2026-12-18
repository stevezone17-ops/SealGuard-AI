"""Permit alternate scoped evidence without rewriting diagnostic recommendations."""

import sqlalchemy as sa
from alembic import op

revision = "p8_evidence_adapters"
down_revision = "p8_alert_lifecycle"
branch_labels = None
depends_on = None


def upgrade():
    op.alter_column("recommendations", "diagnostic_id", nullable=True)
    op.add_column("recommendations", sa.Column("source_key", sa.String(64), nullable=True))
    op.create_unique_constraint(
        "uq_recommendation_evidence", "recommendations", ["workspace_id", "source_key"]
    )


def downgrade():
    # Refuse lossy downgrade if alternate evidence records exist.
    if (
        op.get_bind()
        .execute(sa.text("SELECT 1 FROM recommendations WHERE diagnostic_id IS NULL LIMIT 1"))
        .first()
    ):
        raise RuntimeError("Alternate evidence records prevent lossless downgrade")
    op.drop_constraint("uq_recommendation_evidence", "recommendations", type_="unique")
    op.drop_column("recommendations", "source_key")
    op.alter_column("recommendations", "diagnostic_id", nullable=False)
