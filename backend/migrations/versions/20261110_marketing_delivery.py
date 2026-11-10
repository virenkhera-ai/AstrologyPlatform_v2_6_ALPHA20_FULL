"""marketing delivery outbox"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_mkt_delivery"
down_revision = "20261110_marketing"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("marketing_deliveries",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("event_id", sa.String(100), nullable=False),
        sa.Column("platform", sa.String(24), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="PENDING"),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("last_error_code", sa.String(80)),
        sa.Column("provider_response_code", sa.Integer()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
        sa.UniqueConstraint("event_id", "platform", name="uq_marketing_delivery_event_platform"))
    op.create_index("ix_marketing_deliveries_event_id", "marketing_deliveries", ["event_id"])
    op.create_index("ix_marketing_deliveries_platform", "marketing_deliveries", ["platform"])
    op.create_index("ix_marketing_deliveries_status", "marketing_deliveries", ["status"])
def downgrade():
    op.drop_index("ix_marketing_deliveries_status", table_name="marketing_deliveries")
    op.drop_index("ix_marketing_deliveries_platform", table_name="marketing_deliveries")
    op.drop_index("ix_marketing_deliveries_event_id", table_name="marketing_deliveries")
    op.drop_table("marketing_deliveries")
