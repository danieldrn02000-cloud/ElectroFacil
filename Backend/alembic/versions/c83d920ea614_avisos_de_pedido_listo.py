"""Aviso durable de preparación y reconocimiento por cliente."""
from alembic import op
import sqlalchemy as sa
revision = 'c83d920ea614'
down_revision = 'b62e709ac815'
branch_labels = depends_on = None

def upgrade():
    op.create_table('avisos_pedido_listo',sa.Column('id',sa.Integer(),primary_key=True),
        sa.Column('pedido_id',sa.Integer(),sa.ForeignKey('ordenes_pedido.id'),unique=True,nullable=False),
        sa.Column('registro_usuario',sa.Integer(),sa.ForeignKey('usuarios.registro'),nullable=False),
        sa.Column('visto',sa.Boolean(),nullable=False,server_default=sa.text('false')))
    op.create_index('ix_avisos_pedido_listo_registro_usuario','avisos_pedido_listo',['registro_usuario'])
    op.execute("INSERT INTO avisos_pedido_listo (pedido_id,registro_usuario) SELECT id,registro_usuario FROM ordenes_pedido WHERE estado_pedido IN ('listo','prorroga') AND listo_en IS NOT NULL AND fecha_programada IS NOT NULL AND entregado_en IS NULL AND cancelado_en IS NULL ORDER BY id")

def downgrade():
    if op.get_bind().execute(sa.text('SELECT count(*) FROM avisos_pedido_listo')).scalar():
        raise RuntimeError('Conserva los avisos y sus lecturas antes de revertir esta migración.')
    op.drop_index('ix_avisos_pedido_listo_registro_usuario',table_name='avisos_pedido_listo')
    op.drop_table('avisos_pedido_listo')
