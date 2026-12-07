"""empty message

Revision ID: 5d71f6a3943e
Revises: 02c5abdb89d0
Create Date: 2026-11-05 00:56:58.519334

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = '5d71f6a3943e'
down_revision: Union[str, Sequence[str], None] = '02c5abdb89d0'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
