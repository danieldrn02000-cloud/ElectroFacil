"""Códigos recuperables cifrados y control de intentos de entrega."""
from alembic import op
import sqlalchemy as sa

revision = 'e17c52a940bd'
down_revision = 'd94ab761c032'
branch_labels = depends_on = None

# Los pedidos existentes obtienen credenciales una vez al consultarlas o prepararse.
def upgrade():
    op.add_column('ordenes_pedido', sa.Column('recoleccion_cifrada', sa.Text(), nullable=True))
    op.add_column('ordenes_pedido', sa.Column('intentos_recoleccion', sa.Integer(), server_default=sa.text('0'), nullable=False))
    op.add_column('ordenes_pedido', sa.Column('recoleccion_bloqueada_hasta', sa.DateTime(timezone=True), nullable=True))

def downgrade():
    op.drop_column('ordenes_pedido', 'recoleccion_bloqueada_hasta')
    op.drop_column('ordenes_pedido', 'intentos_recoleccion')
    op.drop_column('ordenes_pedido', 'recoleccion_cifrada')
