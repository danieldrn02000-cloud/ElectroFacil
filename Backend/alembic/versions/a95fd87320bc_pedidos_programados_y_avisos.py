"""Preparación de pedidos físicos programados y avisos persistentes."""
from alembic import op
import sqlalchemy as sa
revision = 'a95fd87320bc'
down_revision = 'f82ac7069d14'
branch_labels = depends_on = None

def upgrade():
    op.add_column('ordenes_pedido', sa.Column('fecha_programada', sa.DateTime(timezone=True)))
    op.create_index('ix_ordenes_pedido_fecha_programada', 'ordenes_pedido', ['fecha_programada'])
    op.add_column('detalles_pedido', sa.Column('listo', sa.Boolean(), nullable=False, server_default=sa.text('false')))
    op.drop_constraint('ck_ordenes_estado_pedido', 'ordenes_pedido', type_='check')
    op.create_check_constraint('ck_ordenes_estado_pedido', 'ordenes_pedido', "estado_pedido IN ('pendiente','listo','cancelado','prorroga','finalizado','mostrador')")
    op.execute("UPDATE ordenes_pedido SET fecha_programada = f.inicio FROM franjas_recoleccion f WHERE franja_id = f.id")
    op.execute("UPDATE ordenes_pedido SET estado_pedido='mostrador' WHERE franja_id IS NULL AND entregado_en IS NOT NULL AND metodo_pago IN ('pago fisico con tarjeta','pago fisico con efectivo')")
    op.execute("UPDATE detalles_pedido SET listo=true WHERE orden_pedido_id IN (SELECT id FROM ordenes_pedido WHERE estado_pedido IN ('listo','finalizado','mostrador'))")
    op.create_table('avisos_pedido',sa.Column('id',sa.Integer(),primary_key=True),sa.Column('pedido_id',sa.Integer(),sa.ForeignKey('ordenes_pedido.id'),unique=True,nullable=False),sa.Column('publicado',sa.Boolean(),nullable=False,server_default=sa.text('false')))
    op.create_table('lecturas_avisos_pedido',sa.Column('registro',sa.Integer(),sa.ForeignKey('usuarios.registro'),primary_key=True),sa.Column('ultimo_evento',sa.Integer(),nullable=False,server_default='0'))
    op.execute("INSERT INTO avisos_pedido (pedido_id) SELECT id FROM ordenes_pedido WHERE estado_pedido='pendiente' AND fecha_programada IS NOT NULL ORDER BY id")

def downgrade():
    if op.get_bind().execute(sa.text('SELECT count(*) FROM avisos_pedido')).scalar():
        raise RuntimeError('Conserva los avisos y pedidos programados antes de revertir.')
    op.drop_table('lecturas_avisos_pedido'); op.drop_table('avisos_pedido')
    op.execute("UPDATE ordenes_pedido SET estado_pedido='finalizado' WHERE estado_pedido='mostrador'")
    op.drop_constraint('ck_ordenes_estado_pedido','ordenes_pedido',type_='check')
    op.create_check_constraint('ck_ordenes_estado_pedido','ordenes_pedido',"estado_pedido IN ('pendiente','listo','cancelado','prorroga','finalizado')")
    op.drop_column('detalles_pedido','listo')
    op.drop_index('ix_ordenes_pedido_fecha_programada',table_name='ordenes_pedido')
    op.drop_column('ordenes_pedido','fecha_programada')
