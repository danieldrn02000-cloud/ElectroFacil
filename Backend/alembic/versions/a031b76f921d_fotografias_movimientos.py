"""Conservar existencias y responsable al registrar movimientos nuevos."""
from alembic import op
import sqlalchemy as sa
revision = 'a031b76f921d'
down_revision = 'f29c01ad673e'
branch_labels = depends_on = None

def upgrade():
    for nombre in ['fisico_anterior', 'fisico_actual', 'reservado_anterior', 'reservado_actual']:
        op.add_column('movimiento_inventario', sa.Column(nombre, sa.Integer(), nullable=True))
    op.add_column('movimiento_inventario', sa.Column('producto_nombre', sa.String(255), nullable=True))
    op.add_column('movimiento_inventario', sa.Column('responsable_rol', sa.String(30), nullable=True))

def downgrade():
    for nombre in ['responsable_rol', 'producto_nombre', 'reservado_actual', 'reservado_anterior', 'fisico_actual', 'fisico_anterior']:
        op.drop_column('movimiento_inventario', nombre)
