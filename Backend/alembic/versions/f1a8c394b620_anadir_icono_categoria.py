"""Añadir referencia del icono SVG de categorías."""
from alembic import op
import sqlalchemy as sa

# Continuar el esquema sin alterar categorías existentes.
revision = "f1a8c394b620"
down_revision = "e8c71d40a932"
branch_labels = None
depends_on = None


def upgrade():
    op.add_column("categorias", sa.Column("icono_url", sa.Text(), nullable=True))


def downgrade():
    op.drop_column("categorias", "icono_url")
