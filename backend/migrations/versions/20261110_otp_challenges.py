"""add OTP challenge storage"""
from alembic import op
import sqlalchemy as sa

revision = "20261110_otp"
down_revision = "13690ff5f210"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "otp_challenges",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("phone_e164", sa.String(length=20), nullable=False),
        sa.Column("code_hash", sa.String(length=128), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("attempts", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("consumed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_otp_challenges_phone_e164", "otp_challenges", ["phone_e164"])
    op.create_index("ix_otp_challenges_expires_at", "otp_challenges", ["expires_at"])
    op.create_index("ix_otp_challenges_created_at", "otp_challenges", ["created_at"])

def downgrade():
    op.drop_index("ix_otp_challenges_created_at", table_name="otp_challenges")
    op.drop_index("ix_otp_challenges_expires_at", table_name="otp_challenges")
    op.drop_index("ix_otp_challenges_phone_e164", table_name="otp_challenges")
    op.drop_table("otp_challenges")
