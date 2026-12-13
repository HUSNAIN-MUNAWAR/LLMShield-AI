"""Add owner scope to targets and scans.

Existing rows are intentionally left unowned. The API excludes those legacy rows
until an operator explicitly assigns them to an authenticated owner.
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa


revision = "0002_owner_scope"
down_revision = "0001_initial_professional_schema"
branch_labels = None
depends_on = None


def _add_owner_column(table: str) -> None:
    inspector = sa.inspect(op.get_bind())
    if "owner_user_id" not in {column["name"] for column in inspector.get_columns(table)}:
        op.add_column(table, sa.Column("owner_user_id", sa.String(), nullable=True))
    indexes = {index["name"] for index in inspector.get_indexes(table)}
    index_name = f"ix_{table}_owner_user_id"
    if index_name not in indexes:
        op.create_index(index_name, table, ["owner_user_id"])


def upgrade() -> None:
    _add_owner_column("targets")
    _add_owner_column("scans")


def downgrade() -> None:
    op.drop_index("ix_scans_owner_user_id", table_name="scans")
    op.drop_column("scans", "owner_user_id")
    op.drop_index("ix_targets_owner_user_id", table_name="targets")
    op.drop_column("targets", "owner_user_id")
