"""add time-bound promotional offers and payment snapshots"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_offers"
down_revision = "20261110_payments"
branch_labels = None
depends_on = None
def upgrade():
    op.create_table("promotional_offers",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("code", sa.String(40), nullable=False),
        sa.Column("title", sa.String(140), nullable=False),
        sa.Column("description", sa.String(500), nullable=False, server_default=""),
        sa.Column("plan_id", sa.Integer(), sa.ForeignKey("plans.id"), nullable=True),
        sa.Column("discount_percent", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("discount_paise", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("bonus_credits", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("starts_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("ends_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_promotional_offers_code", "promotional_offers", ["code"], unique=True)
    op.create_index("ix_promotional_offers_plan_id", "promotional_offers", ["plan_id"])
    op.create_index("ix_promotional_offers_is_active", "promotional_offers", ["is_active"])
    with op.batch_alter_table("payment_orders") as batch:
        batch.add_column(sa.Column("offer_id", sa.Integer(), nullable=True))
        batch.add_column(sa.Column("purchased_bonus_credits", sa.Integer(), nullable=False, server_default="0"))
        batch.create_foreign_key("fk_payment_orders_offer_id", "promotional_offers", ["offer_id"], ["id"])
def downgrade():
    with op.batch_alter_table("payment_orders") as batch:
        batch.drop_constraint("fk_payment_orders_offer_id", type_="foreignkey")
        batch.drop_column("purchased_bonus_credits")
        batch.drop_column("offer_id")
    op.drop_index("ix_promotional_offers_is_active", table_name="promotional_offers")
    op.drop_index("ix_promotional_offers_plan_id", table_name="promotional_offers")
    op.drop_index("ix_promotional_offers_code", table_name="promotional_offers")
    op.drop_table("promotional_offers")
