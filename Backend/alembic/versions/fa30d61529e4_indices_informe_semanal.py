"""Índices de las fechas utilizadas por los informes semanales."""
from alembic import op

revision = 'fa30d61529e4'
down_revision = 'f92b14c607de'
branch_labels = depends_on = None


def upgrade():
    for nombre, columna in [('creacion','creado_en'),('entrega','entregado_en'),('cancelacion','cancelado_en')]:
        op.create_index(f'ix_pedidos_informe_{nombre}', 'ordenes_pedido', [columna])


def downgrade():
    for nombre in ['cancelacion','entrega','creacion']:
        op.drop_index(f'ix_pedidos_informe_{nombre}', table_name='ordenes_pedido')
