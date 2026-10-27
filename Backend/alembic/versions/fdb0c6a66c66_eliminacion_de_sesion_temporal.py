"""eliminacion de sesion temporal

Revision ID: fdb0c6a66c66
Revises: f1fc4758c8e5
Create Date: 2026-10-26 22:32:51.480267

"""
from typing import Sequence, Union

from alembic import op
import sqlalchemy as sa


# revision identifiers, used by Alembic.
revision: str = 'fdb0c6a66c66'
down_revision: Union[str, Sequence[str], None] = 'f1fc4758c8e5'
branch_labels: Union[str, Sequence[str], None] = None
depends_on: Union[str, Sequence[str], None] = None


def upgrade() -> None:
    """Upgrade schema."""
    pass


def downgrade() -> None:
    """Downgrade schema."""
    pass
