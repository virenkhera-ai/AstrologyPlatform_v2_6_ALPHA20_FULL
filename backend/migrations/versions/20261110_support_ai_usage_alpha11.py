"""Support ticketing and AI provider token telemetry for Alpha 11."""
from alembic import op
import sqlalchemy as sa
revision = "20261110_alpha11"
down_revision = "20261110_mkt_vault_retry"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("support_tickets",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("user_id",sa.Integer(),sa.ForeignKey("users.id"),nullable=False),
        sa.Column("subject",sa.String(180),nullable=False),
        sa.Column("category",sa.String(40),nullable=False,server_default="GENERAL"),
        sa.Column("status",sa.String(24),nullable=False,server_default="OPEN"),
        sa.Column("priority",sa.String(16),nullable=False,server_default="NORMAL"),
        sa.Column("created_at",sa.DateTime(timezone=True),nullable=False),
        sa.Column("updated_at",sa.DateTime(timezone=True),nullable=False))
    op.create_index("ix_support_tickets_user_id","support_tickets",["user_id"])
    op.create_index("ix_support_tickets_status","support_tickets",["status"])
    op.create_index("ix_support_tickets_created_at","support_tickets",["created_at"])
    op.create_table("support_ticket_messages",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("ticket_id",sa.Integer(),sa.ForeignKey("support_tickets.id"),nullable=False),
        sa.Column("author_type",sa.String(16),nullable=False),
        sa.Column("author_id",sa.String(80),nullable=False),
        sa.Column("body",sa.Text(),nullable=False),
        sa.Column("created_at",sa.DateTime(timezone=True),nullable=False))
    op.create_index("ix_support_ticket_messages_ticket_id","support_ticket_messages",["ticket_id"])
    op.create_table("ai_provider_usage",
        sa.Column("id",sa.Integer(),primary_key=True),
        sa.Column("provider",sa.String(24),nullable=False),
        sa.Column("model",sa.String(100),nullable=False),
        sa.Column("consultant_id",sa.Integer(),sa.ForeignKey("consultants.id"),nullable=True),
        sa.Column("conversation_id",sa.Integer(),sa.ForeignKey("conversations.id"),nullable=True),
        sa.Column("input_tokens",sa.Integer(),nullable=False,server_default="0"),
        sa.Column("output_tokens",sa.Integer(),nullable=False,server_default="0"),
        sa.Column("total_tokens",sa.Integer(),nullable=False,server_default="0"),
        sa.Column("estimated_cost_microusd",sa.Integer(),nullable=True),
        sa.Column("created_at",sa.DateTime(timezone=True),nullable=False))
    op.create_index("ix_ai_provider_usage_provider","ai_provider_usage",["provider"])
    op.create_index("ix_ai_provider_usage_consultant_id","ai_provider_usage",["consultant_id"])
    op.create_index("ix_ai_provider_usage_conversation_id","ai_provider_usage",["conversation_id"])
    op.create_index("ix_ai_provider_usage_created_at","ai_provider_usage",["created_at"])

def downgrade():
    op.drop_table("ai_provider_usage")
    op.drop_table("support_ticket_messages")
    op.drop_table("support_tickets")
