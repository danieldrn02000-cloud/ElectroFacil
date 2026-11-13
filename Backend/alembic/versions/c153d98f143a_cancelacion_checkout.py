"""Cancelación durable y liberación única de reservas del checkout."""
from alembic import op
import sqlalchemy as sa
revision='c153d98f143a'
down_revision='b042c87e032f'
branch_labels=depends_on=None

def upgrade():
    for nombre in ['cancelacion_solicitada_en','reservas_liberadas_en']:
        op.add_column('intentos_checkout',sa.Column(nombre,sa.DateTime(timezone=True),nullable=True))

def downgrade():
    if op.get_bind().execute(sa.text('SELECT EXISTS(SELECT 1 FROM intentos_checkout WHERE cancelacion_solicitada_en IS NOT NULL)')).scalar():
        raise RuntimeError('No se puede perder el registro de cancelaciones de checkout.')
    op.drop_column('intentos_checkout','reservas_liberadas_en')
    op.drop_column('intentos_checkout','cancelacion_solicitada_en')
