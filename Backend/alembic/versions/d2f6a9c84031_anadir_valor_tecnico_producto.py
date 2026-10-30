"""Añadir valor técnico opcional a los productos existentes."""

from alembic import op
import sqlalchemy as sa


# Continuar la cadena sin modificar revisiones históricas.
revision = "d2f6a9c84031"
down_revision = "b7d91a2c4e60"
branch_labels = None
depends_on = None


# Los productos actuales conservan sus datos y comienzan con valor NULL.
def upgrade() -> None:
    op.add_column("productos", sa.Column("valor", sa.String(100), nullable=True))


def downgrade() -> None:
    op.drop_column("productos", "valor")
