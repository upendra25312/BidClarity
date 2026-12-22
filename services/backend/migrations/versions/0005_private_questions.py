"""Source-linked local clarification drafts and immutable issued workbooks."""

import sqlalchemy as sa
from alembic import op

revision = "0005"
down_revision = "0004"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "private_questions",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("project_id", sa.String(64), nullable=False),
        sa.Column("document_id", sa.String(64), nullable=False),
        sa.Column("document_sha256", sa.String(64), nullable=False),
        sa.Column("encrypted_excerpt", sa.LargeBinary(), nullable=False),
        sa.Column("encrypted_question", sa.LargeBinary(), nullable=False),
        sa.Column("encrypted_impact", sa.LargeBinary(), nullable=False),
        sa.Column("revision", sa.Integer(), nullable=False),
        sa.Column("state", sa.String(20), nullable=False),
        sa.Column("created_by", sa.String(64), nullable=False),
        sa.Column("approved_by", sa.String(64)),
        sa.Column("created_at", sa.Float(), nullable=False),
    )
    op.create_index("ix_private_questions_project_id", "private_questions", ["project_id"])
    op.create_table(
        "private_issues",
        sa.Column("id", sa.String(64), primary_key=True),
        sa.Column("project_id", sa.String(64), nullable=False),
        sa.Column("number", sa.Integer(), nullable=False),
        sa.Column("question_count", sa.Integer(), nullable=False),
        sa.Column("encrypted_workbook", sa.LargeBinary(), nullable=False),
        sa.Column("sha256", sa.String(64), nullable=False),
        sa.Column("issued_by", sa.String(64), nullable=False),
        sa.Column("created_at", sa.Float(), nullable=False),
        sa.UniqueConstraint("project_id", "number", name="uq_private_issue_number"),
    )
    op.create_index("ix_private_issues_project_id", "private_issues", ["project_id"])


def downgrade() -> None:
    op.drop_table("private_issues")
    op.drop_table("private_questions")
