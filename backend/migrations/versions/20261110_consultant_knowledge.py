"""add consultant knowledge documents"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_knowledge"
down_revision = "20261110_profiles"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table(
        "consultant_knowledge_documents",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("consultant_id", sa.Integer(), sa.ForeignKey("consultants.id"), nullable=False),
        sa.Column("title", sa.String(180), nullable=False),
        sa.Column("source_label", sa.String(240), nullable=False, server_default="admin-authored"),
        sa.Column("language_code", sa.String(12), nullable=False, server_default="en"),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("status", sa.String(20), nullable=False, server_default="DRAFT"),
        sa.Column("content_sha256", sa.String(64), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_consultant_knowledge_documents_consultant_id", "consultant_knowledge_documents", ["consultant_id"])
    op.create_index("ix_consultant_knowledge_documents_status", "consultant_knowledge_documents", ["status"])
    op.create_index("ix_consultant_knowledge_documents_content_sha256", "consultant_knowledge_documents", ["content_sha256"])
def downgrade():
    op.drop_index("ix_consultant_knowledge_documents_content_sha256", table_name="consultant_knowledge_documents")
    op.drop_index("ix_consultant_knowledge_documents_status", table_name="consultant_knowledge_documents")
    op.drop_index("ix_consultant_knowledge_documents_consultant_id", table_name="consultant_knowledge_documents")
    op.drop_table("consultant_knowledge_documents")
