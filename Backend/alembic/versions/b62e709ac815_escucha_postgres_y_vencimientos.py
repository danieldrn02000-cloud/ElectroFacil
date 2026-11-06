"""Sustituir el estado de publicación Redis y permitir historial automático."""
from alembic import op
import sqlalchemy as sa
revision = 'b62e709ac815'
down_revision = 'a95fd87320bc'
branch_labels = depends_on = None

def upgrade():
    op.drop_column('avisos_pedido', 'publicado')
    op.alter_column('historial_pedido','usuario_id',existing_type=sa.Integer(),nullable=True)
    op.create_index('ix_pedidos_vencimientos','ordenes_pedido',['limite_retiro','limite_prorroga'],
        postgresql_where=sa.text("estado_pedido IN ('pendiente','listo','prorroga')"))

def downgrade():
    if op.get_bind().execute(sa.text('SELECT count(*) FROM historial_pedido WHERE usuario_id IS NULL')).scalar():
        raise RuntimeError('Hay eventos automáticos que el esquema anterior no admite.')
    op.drop_index('ix_pedidos_vencimientos',table_name='ordenes_pedido')
    op.alter_column('historial_pedido','usuario_id',existing_type=sa.Integer(),nullable=False)
    op.add_column('avisos_pedido',sa.Column('publicado',sa.Boolean(),nullable=False,server_default=sa.text('true')))
