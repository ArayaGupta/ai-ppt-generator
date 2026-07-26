"""Create Phase 1 foundation tables.

Revision ID: 20260726_0001
Revises:
Create Date: 2026-07-26
"""

from alembic import op
import sqlalchemy as sa
from sqlalchemy.dialects import postgresql

revision = "20260726_0001"
down_revision = None
branch_labels = None
depends_on = None


def uuid_column(name: str = "id", primary_key: bool = False, nullable: bool = False) -> sa.Column:
    return sa.Column(name, postgresql.UUID(as_uuid=True), primary_key=primary_key, nullable=nullable)


def timestamps() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
        sa.Column("updated_at", sa.DateTime(timezone=True), nullable=False, server_default=sa.text("now()")),
    ]


def upgrade() -> None:
    op.create_table("users", uuid_column(primary_key=True), sa.Column("email", sa.String(320), nullable=False), sa.Column("password_hash", sa.String(255), nullable=False), sa.Column("full_name", sa.String(120), nullable=False), sa.Column("avatar_url", sa.String(2048)), sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()), sa.Column("is_verified", sa.Boolean(), nullable=False, server_default=sa.false()), *timestamps(), sa.UniqueConstraint("email"))
    op.create_index("ix_users_email", "users", ["email"])
    op.create_table("user_preferences", uuid_column(primary_key=True), uuid_column("user_id"), sa.Column("default_language", sa.String(16), nullable=False, server_default="en"), sa.Column("default_presentation_style", sa.String(64), nullable=False, server_default="professional"), sa.Column("preferred_theme_id", postgresql.UUID(as_uuid=True)), *timestamps(), sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"), sa.UniqueConstraint("user_id"))
    op.create_table("refresh_sessions", uuid_column(primary_key=True), uuid_column("user_id"), sa.Column("token_id", sa.String(128), nullable=False), sa.Column("token_digest", sa.String(64), nullable=False), sa.Column("expires_at", sa.DateTime(timezone=True), nullable=False), sa.Column("revoked_at", sa.DateTime(timezone=True)), *timestamps(), sa.ForeignKeyConstraint(["user_id"], ["users.id"], ondelete="CASCADE"), sa.UniqueConstraint("token_id"), sa.UniqueConstraint("token_digest"))
    op.create_index("ix_refresh_sessions_user_id", "refresh_sessions", ["user_id"])
    op.create_index("ix_refresh_sessions_token_id", "refresh_sessions", ["token_id"])
    op.create_table("themes", uuid_column(primary_key=True), uuid_column("owner_id", nullable=True), sa.Column("name", sa.String(120), nullable=False), sa.Column("category", sa.String(64), nullable=False), sa.Column("definition", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")), sa.Column("is_system", sa.Boolean(), nullable=False, server_default=sa.false()), *timestamps(), sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"))
    op.create_table("presentations", uuid_column(primary_key=True), uuid_column("owner_id"), sa.Column("title", sa.String(250), nullable=False), sa.Column("prompt", sa.Text(), nullable=False), sa.Column("status", sa.String(32), nullable=False, server_default="draft"), uuid_column("theme_id", nullable=True), sa.Column("generated_file_path", sa.String(2048)), sa.Column("deleted_at", sa.DateTime(timezone=True)), *timestamps(), sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"))
    op.create_index("ix_presentations_owner_id", "presentations", ["owner_id"])
    op.create_index("ix_presentations_status", "presentations", ["status"])
    op.create_index("ix_presentations_deleted_at", "presentations", ["deleted_at"])
    op.create_table("presentation_blueprints", uuid_column(primary_key=True), uuid_column("presentation_id"), sa.Column("blueprint", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")), *timestamps(), sa.ForeignKeyConstraint(["presentation_id"], ["presentations.id"], ondelete="CASCADE"), sa.UniqueConstraint("presentation_id"))
    op.create_table("slides", uuid_column(primary_key=True), uuid_column("presentation_id"), sa.Column("position", sa.Integer(), nullable=False), sa.Column("title", sa.String(500), nullable=False), sa.Column("content", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")), sa.Column("speaker_notes", sa.Text()), sa.Column("layout_type", sa.String(64), nullable=False, server_default="content"), *timestamps(), sa.ForeignKeyConstraint(["presentation_id"], ["presentations.id"], ondelete="CASCADE"))
    op.create_index("ix_slides_presentation_id", "slides", ["presentation_id"])
    op.create_table("generation_jobs", uuid_column(primary_key=True), uuid_column("owner_id"), uuid_column("presentation_id", nullable=True), sa.Column("status", sa.String(32), nullable=False, server_default="queued"), sa.Column("progress_percent", sa.Integer(), nullable=False, server_default="0"), sa.Column("current_step", sa.String(255), nullable=False, server_default="Queued"), sa.Column("error_message", sa.Text()), sa.Column("result", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")), sa.Column("completed_at", sa.DateTime(timezone=True)), *timestamps(), sa.ForeignKeyConstraint(["owner_id"], ["users.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["presentation_id"], ["presentations.id"], ondelete="SET NULL"))
    op.create_index("ix_generation_jobs_owner_id", "generation_jobs", ["owner_id"])
    op.create_index("ix_generation_jobs_presentation_id", "generation_jobs", ["presentation_id"])
    op.create_index("ix_generation_jobs_status", "generation_jobs", ["status"])
    op.create_table("audit_records", uuid_column(primary_key=True), uuid_column("actor_id", nullable=True), sa.Column("action", sa.String(128), nullable=False), sa.Column("entity_type", sa.String(128), nullable=False), sa.Column("entity_id", sa.String(64)), sa.Column("metadata_json", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")), *timestamps(), sa.ForeignKeyConstraint(["actor_id"], ["users.id"], ondelete="SET NULL"))
    op.create_index("ix_audit_records_actor_id", "audit_records", ["actor_id"])
    op.create_index("ix_audit_records_action", "audit_records", ["action"])
    op.create_table("presentation_history", uuid_column(primary_key=True), uuid_column("presentation_id"), uuid_column("actor_id", nullable=True), sa.Column("action", sa.String(128), nullable=False), sa.Column("snapshot", postgresql.JSONB(astext_type=sa.Text()), nullable=False, server_default=sa.text("'{}'::jsonb")), *timestamps(), sa.ForeignKeyConstraint(["presentation_id"], ["presentations.id"], ondelete="CASCADE"), sa.ForeignKeyConstraint(["actor_id"], ["users.id"], ondelete="SET NULL"))
    op.create_index("ix_presentation_history_presentation_id", "presentation_history", ["presentation_id"])


def downgrade() -> None:
    for table in ["presentation_history", "audit_records", "generation_jobs", "slides", "presentation_blueprints", "presentations", "themes", "refresh_sessions", "user_preferences", "users"]:
        op.drop_table(table)

