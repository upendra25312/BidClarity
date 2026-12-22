"""Add explicit public-guidance refresh jobs without changing fixture analysis."""

import sqlalchemy as sa
from alembic import op

revision = "0003"
down_revision = "0002"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("jobs", sa.Column("kind", sa.String(24), nullable=False, server_default="analysis"))
    op.add_column("jobs", sa.Column("finding_id", sa.String(64)))
    op.add_column("jobs", sa.Column("request_key", sa.String(100)))
    op.add_column("jobs", sa.Column("request_revision", sa.Integer()))
    op.add_column("jobs", sa.Column("research_status", sa.String(32)))
    op.add_column("jobs", sa.Column("candidate_id", sa.String(64)))
    op.add_column("jobs", sa.Column("provider_calls", sa.Integer(), nullable=False, server_default="0"))
    op.create_index(
        "uq_guidance_refresh_request",
        "jobs",
        ["tenant_id", "opportunity_id", "kind", "request_key"],
        unique=True,
    )


def downgrade() -> None:
    op.drop_index("uq_guidance_refresh_request", table_name="jobs")
    for name in (
        "provider_calls", "candidate_id", "research_status", "request_revision",
        "request_key", "finding_id", "kind",
    ):
        op.drop_column("jobs", name)
