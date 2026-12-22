"""Idempotent opportunity and job creation."""

import sqlalchemy as sa
from alembic import op

revision = "0002"
down_revision = "0001"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.add_column("opportunities", sa.Column("request_key", sa.String(100)))
    op.add_column("opportunities", sa.Column("request_hash", sa.String(64)))
    op.create_index(
        "uq_creation_request", "opportunities", ["tenant_id", "request_key"], unique=True
    )


def downgrade() -> None:
    op.drop_index("uq_creation_request", table_name="opportunities")
    op.drop_column("opportunities", "request_hash")
    op.drop_column("opportunities", "request_key")
