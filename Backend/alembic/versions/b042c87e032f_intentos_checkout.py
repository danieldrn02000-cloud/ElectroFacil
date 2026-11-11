"""Reservas de checkout anteriores a la confirmación de pago."""
from alembic import op
import sqlalchemy as sa
revision='b042c87e032f'
down_revision='a031b76f921d'
branch_labels=depends_on=None

def upgrade():
    op.create_table('intentos_checkout',sa.Column('id',sa.String(36),primary_key=True),
        sa.Column('registro',sa.Integer(),sa.ForeignKey('usuarios.registro'),nullable=False),
        sa.Column('carrito_id',sa.Integer(),sa.ForeignKey('carritos.id'),nullable=False),
        sa.Column('franja_id',sa.Integer(),sa.ForeignKey('franjas_recoleccion.id'),nullable=False),
        sa.Column('fecha_programada',sa.DateTime(timezone=True),nullable=False),sa.Column('total',sa.Numeric(12,2),nullable=False),
        sa.Column('items',sa.JSON(),nullable=False),sa.Column('estado',sa.String(30),nullable=False),
        sa.Column('preference_id',sa.String(150)),sa.Column('checkout_url',sa.String(1000)),
        sa.Column('rechazo_ignorado',sa.String(100)),sa.Column('payment_id',sa.String(100),unique=True),sa.Column('pedido_id',sa.Integer(),sa.ForeignKey('ordenes_pedido.id')),
        sa.Column('creado_en',sa.DateTime(timezone=True),server_default=sa.func.now(),nullable=False))
    op.create_index('ix_intentos_checkout_registro','intentos_checkout',['registro'])
    op.create_index('ix_intentos_checkout_carrito_id','intentos_checkout',['carrito_id'])

def downgrade():
    if op.get_bind().execute(sa.text('SELECT EXISTS(SELECT 1 FROM intentos_checkout)')).scalar():
        raise RuntimeError('No se pueden eliminar intentos con reservas o pagos registrados.')
    op.drop_table('intentos_checkout')
