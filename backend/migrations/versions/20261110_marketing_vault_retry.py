"""encrypted marketing credentials and retry scheduling"""
from alembic import op
import sqlalchemy as sa
revision = "20261110_mkt_vault_retry"
down_revision = "20261110_mkt_delivery"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table("marketing_credential_vault",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("platform", sa.String(24), nullable=False, unique=True),
        sa.Column("encrypted_payload", sa.Text(), nullable=False),
        sa.Column("key_version", sa.String(40), nullable=False, server_default="FERNET_V1"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False))
    op.create_index("ix_marketing_credential_vault_platform", "marketing_credential_vault", ["platform"])
    op.add_column("marketing_deliveries", sa.Column("next_attempt_at", sa.DateTime(timezone=True), nullable=True))
    op.create_index("ix_marketing_deliveries_next_attempt_at", "marketing_deliveries", ["next_attempt_at"])

def downgrade():
    op.drop_index("ix_marketing_deliveries_next_attempt_at", table_name="marketing_deliveries")
    op.drop_column("marketing_deliveries", "next_attempt_at")
    op.drop_index("ix_marketing_credential_vault_platform", table_name="marketing_credential_vault")
    op.drop_table("marketing_credential_vault")
