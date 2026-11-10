"""add chat usage pricing audit"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_chat_usage"
down_revision = "20261110_payments"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table(
        "chat_usage",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("consultant_id", sa.Integer(), sa.ForeignKey("consultants.id"), nullable=False),
        sa.Column("conversation_id", sa.Integer(), sa.ForeignKey("conversations.id"), nullable=False),
        sa.Column("message_id", sa.Integer(), sa.ForeignKey("messages.id"), nullable=False),
        sa.Column("usage_type", sa.String(24), nullable=False, server_default="TEXT"),
        sa.Column("credits_charged", sa.Integer(), nullable=False, server_default="1"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_chat_usage_user_id", "chat_usage", ["user_id"])
    op.create_index("ix_chat_usage_consultant_id", "chat_usage", ["consultant_id"])
    op.create_index("ix_chat_usage_conversation_id", "chat_usage", ["conversation_id"])
    op.create_index("ix_chat_usage_message_id", "chat_usage", ["message_id"], unique=True)
def downgrade():
    op.drop_index("ix_chat_usage_message_id", table_name="chat_usage")
    op.drop_index("ix_chat_usage_conversation_id", table_name="chat_usage")
    op.drop_index("ix_chat_usage_consultant_id", table_name="chat_usage")
    op.drop_index("ix_chat_usage_user_id", table_name="chat_usage")
    op.drop_table("chat_usage")
