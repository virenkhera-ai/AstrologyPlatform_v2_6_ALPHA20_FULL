"""add user birth profile and consultant memory"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_profiles"
down_revision = "20261110_chat_usage"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table(
        "birth_profiles",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("full_name", sa.String(160), nullable=False),
        sa.Column("gender", sa.String(30), nullable=True),
        sa.Column("birth_date", sa.String(10), nullable=False),
        sa.Column("birth_time", sa.String(8), nullable=True),
        sa.Column("birth_time_accuracy", sa.String(20), nullable=False, server_default="exact"),
        sa.Column("birth_place", sa.String(240), nullable=False),
        sa.Column("latitude", sa.Float(), nullable=True),
        sa.Column("longitude", sa.Float(), nullable=True),
        sa.Column("timezone_name", sa.String(80), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_birth_profiles_user_id", "birth_profiles", ["user_id"], unique=True)
    op.create_table(
        "conversation_memories",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("consultant_id", sa.Integer(), sa.ForeignKey("consultants.id"), nullable=False),
        sa.Column("memory_text", sa.Text(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("user_id", "consultant_id", name="uq_memory_user_consultant"),
    )
    op.create_index("ix_conversation_memories_user_id", "conversation_memories", ["user_id"])
    op.create_index("ix_conversation_memories_consultant_id", "conversation_memories", ["consultant_id"])
def downgrade():
    op.drop_index("ix_conversation_memories_consultant_id", table_name="conversation_memories")
    op.drop_index("ix_conversation_memories_user_id", table_name="conversation_memories")
    op.drop_table("conversation_memories")
    op.drop_index("ix_birth_profiles_user_id", table_name="birth_profiles")
    op.drop_table("birth_profiles")
