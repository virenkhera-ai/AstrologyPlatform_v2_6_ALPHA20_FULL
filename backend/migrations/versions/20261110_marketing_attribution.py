"""marketing event collection and attribution journey"""
from alembic import op
import sqlalchemy as sa

revision = "20261110_marketing"
down_revision = "20261110_admin_refunds"
branch_labels = None
depends_on = None

def upgrade():
    op.create_table(
        "marketing_events",
        sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("event_id", sa.String(100), nullable=False, unique=True),
        sa.Column("event_name", sa.String(48), nullable=False),
        sa.Column("anonymous_id", sa.String(100), nullable=False),
        sa.Column("user_id", sa.Integer(), sa.ForeignKey("users.id"), nullable=True),
        sa.Column("platform", sa.String(24), nullable=False, server_default="ANDROID"),
        sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("received_at", sa.DateTime(timezone=True), nullable=False),
        sa.Column("source", sa.String(80)), sa.Column("medium", sa.String(80)),
        sa.Column("campaign", sa.String(160)), sa.Column("campaign_id", sa.String(120)),
        sa.Column("adset_id", sa.String(120)), sa.Column("ad_id", sa.String(120)),
        sa.Column("click_id", sa.String(240)), sa.Column("value_paise", sa.Integer()),
        sa.Column("currency", sa.String(3)),
        sa.Column("consent_marketing", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("safe_metadata_json", sa.Text(), nullable=False, server_default="{}"),
    )
    op.create_index("ix_marketing_events_event_id", "marketing_events", ["event_id"])
    op.create_index("ix_marketing_events_event_name", "marketing_events", ["event_name"])
    op.create_index("ix_marketing_events_anonymous_id", "marketing_events", ["anonymous_id"])
    op.create_index("ix_marketing_events_user_id", "marketing_events", ["user_id"])
    op.create_index("ix_marketing_events_occurred_at", "marketing_events", ["occurred_at"])
    op.create_table(
        "attribution_touches", sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("anonymous_id", sa.String(100), nullable=False),
        sa.Column("event_id", sa.String(100), nullable=False, unique=True),
        sa.Column("event_name", sa.String(48), nullable=False),
        sa.Column("source", sa.String(80)), sa.Column("medium", sa.String(80)),
        sa.Column("campaign", sa.String(160)), sa.Column("campaign_id", sa.String(120)),
        sa.Column("adset_id", sa.String(120)), sa.Column("ad_id", sa.String(120)),
        sa.Column("click_id", sa.String(240)), sa.Column("occurred_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_attribution_touches_anonymous_id", "attribution_touches", ["anonymous_id"])
    op.create_index("ix_attribution_touches_event_id", "attribution_touches", ["event_id"])
    op.create_index("ix_attribution_touches_event_name", "attribution_touches", ["event_name"])
    op.create_index("ix_attribution_touches_occurred_at", "attribution_touches", ["occurred_at"])
    op.create_table(
        "marketing_platform_configs", sa.Column("id", sa.Integer(), primary_key=True),
        sa.Column("platform", sa.String(24), nullable=False, unique=True),
        sa.Column("is_enabled", sa.Boolean(), nullable=False, server_default=sa.false()),
        sa.Column("test_mode", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("event_mapping_json", sa.Text(), nullable=False, server_default="{}"),
        sa.Column("credential_status", sa.String(24), nullable=False, server_default="NOT_CONFIGURED"),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False),
    )
    op.create_index("ix_marketing_platform_configs_platform", "marketing_platform_configs", ["platform"])

def downgrade():
    op.drop_index("ix_marketing_platform_configs_platform", table_name="marketing_platform_configs")
    op.drop_table("marketing_platform_configs")
    for name in ("ix_attribution_touches_occurred_at", "ix_attribution_touches_event_name", "ix_attribution_touches_event_id", "ix_attribution_touches_anonymous_id"):
        op.drop_index(name, table_name="attribution_touches")
    op.drop_table("attribution_touches")
    for name in ("ix_marketing_events_occurred_at", "ix_marketing_events_user_id", "ix_marketing_events_anonymous_id", "ix_marketing_events_event_name", "ix_marketing_events_event_id"):
        op.drop_index(name, table_name="marketing_events")
    op.drop_table("marketing_events")
