"""Estado de disponibilidad calculado a partir de existencias y referencia."""
from alembic import op
import sqlalchemy as sa
revision = 'd94ab761c032'
down_revision = 'c83d920ea614'
branch_labels = depends_on = None

def upgrade():
    op.add_column('productos',sa.Column('estado',sa.String(16),sa.Computed("CASE WHEN stock_disponible <= 0 THEN 'agotado' WHEN stock_disponible < stock_referencia THEN 'escaso' ELSE 'disponible' END",persisted=True),nullable=False))

def downgrade():
    op.drop_column('productos','estado')
