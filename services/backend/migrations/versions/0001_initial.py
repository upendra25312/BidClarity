"""Initial durable local fixture schema."""

import sqlalchemy as sa
from alembic import op

revision = "0001"
down_revision = None
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "demo_sessions",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("token_hash", sa.String(64), unique=True),
        sa.Column("expires_at", sa.Float(), nullable=False),
    )
    op.create_table(
        "opportunities",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("tenant_id", sa.String(64)),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("payload", sa.JSON(), nullable=False),
    )
    op.create_index("ix_opportunities_tenant_id", "opportunities", ["tenant_id"])
    op.create_table(
        "jobs",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("opportunity_id", sa.String(64)),
        sa.Column("tenant_id", sa.String(64)),
        sa.Column("state", sa.String(20)),
        sa.Column("stage", sa.Integer(), nullable=False),
        sa.Column("attempts", sa.Integer()),
        sa.Column("lease_until", sa.Float()),
        sa.Column("lease_token", sa.String(64)),
        sa.Column("error", sa.String(200)),
    )
    op.create_index("ix_jobs_opportunity_id", "jobs", ["opportunity_id"])
    op.create_index("ix_jobs_tenant_id", "jobs", ["tenant_id"])
    op.create_table(
        "issues",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("opportunity_id", sa.String(64)),
        sa.Column("tenant_id", sa.String(64)),
        sa.Column("idempotency_key", sa.String(100)),
        sa.Column("request_revision", sa.Integer()),
        sa.Column("snapshot", sa.JSON()),
        sa.Column("client_file", sa.LargeBinary()),
        sa.Column("internal_file", sa.LargeBinary()),
    )
    op.create_index("ix_issues_opportunity_id", "issues", ["opportunity_id"])
    op.create_index("ix_issues_tenant_id", "issues", ["tenant_id"])
    op.create_index(
        "uq_issue_request", "issues", ["opportunity_id", "idempotency_key"], unique=True
    )
    op.create_table(
        "worker_heartbeats",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("seen_at", sa.Float()),
    )


def downgrade() -> None:
    for name in ["worker_heartbeats", "issues", "jobs", "opportunities", "demo_sessions"]:
        op.drop_table(name)
