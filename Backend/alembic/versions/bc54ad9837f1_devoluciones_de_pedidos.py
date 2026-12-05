"""Registrar devoluciones en efectivo en el pedido."""

from alembic import op
import sqlalchemy as sa

revision = 'bc54ad9837f1'
down_revision = 'ab28d4ee49c0'
branch_labels = None
depends_on = None

ESTADOS = "'pendiente', 'rechazado', 'finalizado', 'reembolso', 'reembolso pendiente'"


def upgrade():
    op.add_column('ordenes_pedido', sa.Column('devolucion_cifrada', sa.Text()))
    op.add_column('ordenes_pedido', sa.Column('importe_devolucion', sa.Numeric(12, 2)))
    op.add_column('ordenes_pedido', sa.Column('devuelto_en', sa.DateTime(timezone=True)))
    op.add_column('ordenes_pedido', sa.Column('intentos_devolucion', sa.Integer(), nullable=False, server_default='0'))
    op.add_column('ordenes_pedido', sa.Column('devolucion_bloqueada_hasta', sa.DateTime(timezone=True)))
    op.drop_constraint('ck_ordenes_estado_pago', 'ordenes_pedido', type_='check')
    op.create_check_constraint('ck_ordenes_estado_pago', 'ordenes_pedido',
                               f"estado_pago IN ({ESTADOS}, 'devolucion completada')")


def downgrade():
    op.drop_constraint('ck_ordenes_estado_pago', 'ordenes_pedido', type_='check')
    op.execute("UPDATE ordenes_pedido SET estado_pago = 'reembolso' WHERE estado_pago = 'devolucion completada'")
    op.create_check_constraint('ck_ordenes_estado_pago', 'ordenes_pedido', f"estado_pago IN ({ESTADOS})")
    for columna in ('devolucion_bloqueada_hasta', 'intentos_devolucion', 'devuelto_en',
                    'importe_devolucion', 'devolucion_cifrada'):
        op.drop_column('ordenes_pedido', columna)
