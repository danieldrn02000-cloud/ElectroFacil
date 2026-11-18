"""Conservar intentos sin pedido y avisar cancelaciones al cliente."""
from alembic import op
import sqlalchemy as sa

revision = 'f6a218c905de'
down_revision = 'f593be2087ad'
branch_labels = depends_on = None


def upgrade():
    op.alter_column('pago_virtual', 'pedido_id', existing_type=sa.Integer(), nullable=True)
    op.alter_column('evento_pago', 'pago_id', existing_type=sa.Integer(), nullable=True)
    op.add_column('evento_pago', sa.Column('intento_checkout_id', sa.String(36), nullable=True))
    op.create_foreign_key('fk_evento_checkout', 'evento_pago', 'intentos_checkout', ['intento_checkout_id'], ['id'])
    op.create_index('ix_evento_pago_intento_checkout_id', 'evento_pago', ['intento_checkout_id'])
    op.add_column('evento_pago', sa.Column('importe', sa.Numeric(12, 2), nullable=True))
    op.add_column('evento_pago', sa.Column('clave_evento', sa.String(150), nullable=True))
    op.create_unique_constraint('uq_evento_pago_clave_evento', 'evento_pago', ['clave_evento'])
    op.add_column('avisos_pedido_listo', sa.Column('tipo', sa.String(16), nullable=False, server_default='listo'))
    op.create_check_constraint('ck_aviso_cliente_tipo', 'avisos_pedido_listo', "tipo IN ('listo', 'cancelado')")


def downgrade():
    if op.get_bind().execute(sa.text("SELECT EXISTS(SELECT 1 FROM evento_pago WHERE intento_checkout_id IS NOT NULL) OR EXISTS(SELECT 1 FROM avisos_pedido_listo WHERE tipo='cancelado')")).scalar():
        raise RuntimeError('Conserva el historial de intentos y las cancelaciones antes de revertir.')
    op.drop_constraint('ck_aviso_cliente_tipo', 'avisos_pedido_listo', type_='check')
    op.drop_column('avisos_pedido_listo', 'tipo')
    op.drop_constraint('uq_evento_pago_clave_evento', 'evento_pago', type_='unique')
    op.drop_column('evento_pago', 'clave_evento')
    op.drop_column('evento_pago', 'importe')
    op.drop_index('ix_evento_pago_intento_checkout_id', table_name='evento_pago')
    op.drop_constraint('fk_evento_checkout', 'evento_pago', type_='foreignkey')
    op.drop_column('evento_pago', 'intento_checkout_id')
    op.alter_column('evento_pago', 'pago_id', existing_type=sa.Integer(), nullable=False)
    op.alter_column('pago_virtual', 'pedido_id', existing_type=sa.Integer(), nullable=False)
