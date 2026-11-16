"""Permitir pagar en línea un pedido previamente creado en mostrador."""
from alembic import op
import sqlalchemy as sa

revision = 'f593be2087ad'
down_revision = 'f486ac1276cd'
branch_labels = depends_on = None


def upgrade():
    op.add_column('intentos_checkout', sa.Column('pedido_objetivo_id', sa.Integer(), nullable=True))
    op.create_foreign_key('fk_checkout_pedido_objetivo', 'intentos_checkout', 'ordenes_pedido', ['pedido_objetivo_id'], ['id'])
    op.create_index('ix_intentos_checkout_pedido_objetivo_id', 'intentos_checkout', ['pedido_objetivo_id'])


def downgrade():
    if op.get_bind().execute(sa.text('SELECT EXISTS(SELECT 1 FROM intentos_checkout WHERE pedido_objetivo_id IS NOT NULL)')).scalar():
        raise RuntimeError('Conserva los intentos de pago de pedidos existentes antes de revertir.')
    op.drop_index('ix_intentos_checkout_pedido_objetivo_id', table_name='intentos_checkout')
    op.drop_constraint('fk_checkout_pedido_objetivo', 'intentos_checkout', type_='foreignkey')
    op.drop_column('intentos_checkout', 'pedido_objetivo_id')
