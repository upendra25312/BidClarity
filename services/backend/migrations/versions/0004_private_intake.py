"""Isolated local private users, projects and encrypted documents."""

import sqlalchemy as sa
from alembic import op

revision = "0004"
down_revision = "0003"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table("private_users", sa.Column("id", sa.String(64), primary_key=True), sa.Column("username", sa.String(80), nullable=False, unique=True), sa.Column("salt", sa.String(64), nullable=False), sa.Column("password_hash", sa.String(128), nullable=False))
    op.create_table("private_sessions", sa.Column("token_hash", sa.String(64), primary_key=True), sa.Column("user_id", sa.String(64), nullable=False), sa.Column("expires_at", sa.Float(), nullable=False))
    op.create_index("ix_private_sessions_user_id", "private_sessions", ["user_id"])
    op.create_table("private_login_attempts", sa.Column("id", sa.String(64), primary_key=True), sa.Column("username", sa.String(80), nullable=False), sa.Column("created_at", sa.Float(), nullable=False))
    op.create_index("ix_private_login_attempts_username", "private_login_attempts", ["username"])
    op.create_table("private_projects", sa.Column("id", sa.String(64), primary_key=True), sa.Column("encrypted_name", sa.LargeBinary(), nullable=False), sa.Column("owner_id", sa.String(64), nullable=False), sa.Column("created_at", sa.Float(), nullable=False))
    op.create_table("private_memberships", sa.Column("project_id", sa.String(64), primary_key=True), sa.Column("user_id", sa.String(64), primary_key=True), sa.Column("role", sa.String(20), nullable=False))
    op.create_table("private_documents", sa.Column("id", sa.String(64), primary_key=True), sa.Column("project_id", sa.String(64), nullable=False), sa.Column("encrypted_name", sa.LargeBinary(), nullable=False), sa.Column("sha256", sa.String(64), nullable=False), sa.Column("encrypted_original", sa.LargeBinary(), nullable=False), sa.Column("encrypted_text", sa.LargeBinary(), nullable=False), sa.Column("extraction_status", sa.String(20), nullable=False), sa.Column("unprocessed", sa.JSON(), nullable=False), sa.Column("created_at", sa.Float(), nullable=False))
    op.create_index("ix_private_documents_project_id", "private_documents", ["project_id"])
    op.create_table("private_events", sa.Column("id", sa.String(64), primary_key=True), sa.Column("actor_id", sa.String(64), nullable=False), sa.Column("action", sa.String(40), nullable=False), sa.Column("target_id", sa.String(64), nullable=False), sa.Column("created_at", sa.Float(), nullable=False))


def downgrade() -> None:
    for name in ("private_events", "private_documents", "private_memberships", "private_projects", "private_login_attempts", "private_sessions", "private_users"):
        op.drop_table(name)
