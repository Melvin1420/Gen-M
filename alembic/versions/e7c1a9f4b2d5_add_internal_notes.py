"""add ticket_messages.is_internal for staff-only notes

Revision ID: e7c1a9f4b2d5
Revises: d4b8e2a1f6c3
Create Date: 2027-01-02 00:00:00.000000

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


revision: str = 'e7c1a9f4b2d5'
down_revision: Union[str, None] = 'd4b8e2a1f6c3'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    op.add_column(
        "ticket_messages",
        sa.Column("is_internal", sa.Boolean(), nullable=False, server_default="0"),
    )


def downgrade() -> None:
    op.drop_column("ticket_messages", "is_internal")
