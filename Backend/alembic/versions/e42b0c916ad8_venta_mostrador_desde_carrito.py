"""Relacionar ventas con su carrito y distinguir efectivo de tarjeta en mostrador."""
from alembic import op
import sqlalchemy as sa

revision = 'e42b0c916ad8'
down_revision = 'd891e3a720f6'
branch_labels = None
depends_on = None


# Se conservan los métodos antiguos y las franjas de pedidos existentes.
def upgrade():
    op.drop_constraint('ck_ordenes_metodo_pago', 'ordenes_pedido', type_='check')
    op.create_check_constraint('ck_ordenes_metodo_pago', 'ordenes_pedido', "metodo_pago IN ('fisico', 'virtual', 'pago fisico con tarjeta', 'pago fisico con efectivo')")
    op.alter_column('ordenes_pedido', 'franja_id', existing_type=sa.Integer(), nullable=True)
    op.add_column('ordenes_pedido', sa.Column('carrito_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_pedido_carrito_origen', 'ordenes_pedido', 'carritos', ['carrito_id'], ['id'], ondelete='RESTRICT')
    op.create_unique_constraint('uq_pedido_carrito', 'ordenes_pedido', ['carrito_id'])
    op.create_check_constraint('ck_pedido_franja_mostrador', 'ordenes_pedido', "franja_id IS NOT NULL OR metodo_pago IN ('pago fisico con tarjeta', 'pago fisico con efectivo')")


def downgrade():
    # No perder el origen ni el método de las ventas reales para forzar el esquema anterior.
    if op.get_bind().execute(sa.text("SELECT count(*) FROM ordenes_pedido WHERE carrito_id IS NOT NULL OR franja_id IS NULL OR metodo_pago NOT IN ('fisico','virtual')")).scalar():
        raise RuntimeError('Conserva las ventas de mostrador antes de revertir esta migración.')
    op.drop_constraint('ck_pedido_franja_mostrador', 'ordenes_pedido', type_='check')
    op.drop_constraint('uq_pedido_carrito', 'ordenes_pedido', type_='unique')
    op.drop_constraint('fk_pedido_carrito_origen', 'ordenes_pedido', type_='foreignkey')
    op.drop_column('ordenes_pedido', 'carrito_id')
    op.alter_column('ordenes_pedido', 'franja_id', existing_type=sa.Integer(), nullable=False)
    op.drop_constraint('ck_ordenes_metodo_pago', 'ordenes_pedido', type_='check')
    op.create_check_constraint('ck_ordenes_metodo_pago', 'ordenes_pedido', "metodo_pago IN ('fisico', 'virtual')")
