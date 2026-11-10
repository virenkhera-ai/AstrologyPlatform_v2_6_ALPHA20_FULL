"""v2.6 alpha4 consultant controls and refund records"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_admin_refunds"
down_revision = "20261110_admin_auth"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "refund_records",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("payment_order_id", sa.Integer(), sa.ForeignKey("payment_orders.id"), nullable=False),
        sa.Column("gateway_refund_id", sa.String(100), nullable=False),
        sa.Column("amount_paise", sa.Integer(), nullable=False),
        sa.Column("status", sa.String(24), nullable=False, server_default="PENDING"),
        sa.Column("reason", sa.String(240), nullable=False),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_refund_records_payment_order_id", "refund_records", ["payment_order_id"])
    op.create_index("ix_refund_records_gateway_refund_id", "refund_records", ["gateway_refund_id"], unique=True)
    op.create_index("ix_refund_records_status", "refund_records", ["status"])

def downgrade():
    op.drop_table("refund_records")
