"""Solicitudes por producto para pedidos entregados y exclusiones de garantía."""
from alembic import op
import sqlalchemy as sa

revision = 'd264ea9054ab'
down_revision = 'c153d98f143a'
branch_labels = depends_on = None


def upgrade():
    # Cada categoría aparece una sola vez en la lista informativa y de validación.
    op.create_table(
        'categorias_sin_garantia',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('nombre', sa.String(100), nullable=False),
        sa.Column('categoria_id', sa.Integer(), sa.ForeignKey('categorias.id', ondelete='RESTRICT'), nullable=False, unique=True),
    )
    op.add_column('reembolso', sa.Column('pedido_id', sa.Integer(), sa.ForeignKey('ordenes_pedido.id'), nullable=True))
    op.add_column('reembolso', sa.Column('detalle_pedido_id', sa.Integer(), sa.ForeignKey('detalles_pedido.id'), nullable=True))
    op.add_column('reembolso', sa.Column('metodo_devolucion', sa.String(20), nullable=True))
    op.add_column('reembolso', sa.Column('estado_legacy', sa.String(30), nullable=True))
    for campo in ['cancelado_en', 'reembolsado_en']:
        op.add_column('reembolso', sa.Column(campo, sa.DateTime(timezone=True), nullable=True))
    op.create_index('ix_reembolso_pedido_id', 'reembolso', ['pedido_id'])
    op.create_index('ix_reembolso_detalle_pedido_id', 'reembolso', ['detalle_pedido_id'])
    op.alter_column('reembolso', 'pago_id', existing_type=sa.Integer(), nullable=True)

    # Conservar el estado financiero anterior; la nueva columna representa solo la decisión.
    op.drop_constraint('ck_reembolso_1', 'reembolso', type_='check')
    op.execute('UPDATE reembolso SET estado_legacy=estado_solicitud')
    op.execute("UPDATE reembolso SET estado_solicitud=CASE estado_solicitud WHEN 'solicitado' THEN 'pendiente' WHEN 'rechazado' THEN 'denegado' ELSE 'aprobado' END")
    op.execute("UPDATE reembolso r SET pedido_id=p.pedido_id,metodo_devolucion='en_linea' FROM pago_virtual p WHERE r.pago_id=p.id")
    op.execute("UPDATE reembolso SET reembolsado_en=creado_en_mp WHERE estado_legacy='completado'")
    op.alter_column('reembolso', 'estado_solicitud', server_default=sa.text("'pendiente'"))
    op.create_check_constraint('ck_reembolso_1', 'reembolso', "estado_solicitud IN ('pendiente','aprobado','denegado','cancelado')")


def downgrade():
    # Las solicitudes físicas y exclusiones nuevas no pueden representarse en el esquema anterior.
    hay_datos_nuevos = op.get_bind().execute(sa.text(
        'SELECT EXISTS(SELECT 1 FROM reembolso WHERE estado_legacy IS NULL OR detalle_pedido_id IS NOT NULL) '
        'OR EXISTS(SELECT 1 FROM categorias_sin_garantia)'
    )).scalar()
    if hay_datos_nuevos:
        raise RuntimeError('Conserva las solicitudes y exclusiones nuevas antes de revertir.')
    op.drop_constraint('ck_reembolso_1', 'reembolso', type_='check')
    op.execute('UPDATE reembolso SET estado_solicitud=estado_legacy')
    op.alter_column('reembolso', 'estado_solicitud', server_default=sa.text("'solicitado'"))
    op.create_check_constraint('ck_reembolso_1', 'reembolso', "estado_solicitud IN ('solicitado','rechazado','aceptado','procesando','completado','requiere_revision')")
    op.alter_column('reembolso', 'pago_id', existing_type=sa.Integer(), nullable=False)
    op.drop_index('ix_reembolso_pedido_id', table_name='reembolso')
    op.drop_index('ix_reembolso_detalle_pedido_id', table_name='reembolso')
    for campo in ['pedido_id', 'detalle_pedido_id', 'metodo_devolucion', 'estado_legacy', 'cancelado_en', 'reembolsado_en']:
        op.drop_column('reembolso', campo)
    op.drop_table('categorias_sin_garantia')
