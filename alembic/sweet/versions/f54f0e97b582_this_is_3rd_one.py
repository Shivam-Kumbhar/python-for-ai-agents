"""this is 3rd one

Revision ID: f54f0e97b582
Revises: 5d71f6a3943e
Create Date: 2026-11-05 01:46:13.115478

"""

from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = "f54f0e97b582"
down_revision: Union[str, Sequence[str], None] = "5d71f6a3943e"
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    op.add_column("students", sa.Column("email", sa.String(100), nullable=False))


def downgrade() -> None:
    """Downgrade schema."""
    op.drop_column("students", "email")
