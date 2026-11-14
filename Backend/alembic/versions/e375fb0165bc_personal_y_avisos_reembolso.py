"""Avisos durables por solicitud y lectura individual del personal."""
from alembic import op
import sqlalchemy as sa

revision = 'e375fb0165bc'
down_revision = 'd264ea9054ab'
branch_labels = depends_on = None


def upgrade():
    op.create_table('avisos_reembolso',
        sa.Column('id', sa.Integer(), primary_key=True),
        sa.Column('reembolso_id', sa.Integer(), sa.ForeignKey('reembolso.id'), nullable=False, unique=True))
    op.create_table('lecturas_avisos_reembolso',
        sa.Column('registro', sa.Integer(), sa.ForeignKey('usuarios.registro'), primary_key=True),
        sa.Column('ultimo_evento', sa.Integer(), nullable=False, server_default=sa.text('0')))
    # Recuperar las solicitudes pendientes creadas antes de habilitar los avisos.
    op.execute("INSERT INTO avisos_reembolso (reembolso_id) SELECT id FROM reembolso WHERE estado_solicitud='pendiente' ORDER BY creado_en,id")


def downgrade():
    if op.get_bind().execute(sa.text('SELECT EXISTS(SELECT 1 FROM avisos_reembolso) OR EXISTS(SELECT 1 FROM lecturas_avisos_reembolso)')).scalar():
        raise RuntimeError('Conserva los avisos y las lecturas antes de revertir esta migración.')
    op.drop_table('lecturas_avisos_reembolso')
    op.drop_table('avisos_reembolso')
