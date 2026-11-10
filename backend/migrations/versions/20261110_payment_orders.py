"""add Razorpay payment orders"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_payments"
down_revision = "20261110_sessions"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table(
        "payment_orders",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=False),
        sa.Column("plan_id", sa.Integer(), sa.ForeignKey("plans.id"), nullable=False),
        sa.Column("gateway_order_id", sa.String(100), nullable=False),
        sa.Column("gateway_payment_id", sa.String(100), nullable=True),
        sa.Column("amount_paise", sa.Integer(), nullable=False),
        sa.Column("currency", sa.String(3), nullable=False, server_default="INR"),
        sa.Column("status", sa.String(24), nullable=False, server_default="CREATED"),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("paid_at", sa.DateTime(timezone=True), nullable=True),
    )
    op.create_index("ix_payment_orders_user_id", "payment_orders", ["user_id"])
    op.create_index("ix_payment_orders_gateway_order_id", "payment_orders", ["gateway_order_id"], unique=True)
    op.create_index("ix_payment_orders_gateway_payment_id", "payment_orders", ["gateway_payment_id"], unique=True)
    op.create_index("ix_payment_orders_status", "payment_orders", ["status"])
def downgrade():
    op.drop_index("ix_payment_orders_status", table_name="payment_orders")
    op.drop_index("ix_payment_orders_gateway_payment_id", table_name="payment_orders")
    op.drop_index("ix_payment_orders_gateway_order_id", table_name="payment_orders")
    op.drop_index("ix_payment_orders_user_id", table_name="payment_orders")
    op.drop_table("payment_orders")
