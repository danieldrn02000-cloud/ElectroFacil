"""Separar la aprobación del cobro en efectivo con un código de seis dígitos."""
from alembic import op
import sqlalchemy as sa

revision = 'f486ac1276cd'
down_revision = 'e375fb0165bc'
branch_labels = depends_on = None


def upgrade():
    op.add_column('reembolso', sa.Column('finalizado', sa.Boolean(), nullable=False, server_default=sa.false()))
    op.add_column('reembolso', sa.Column('codigo', sa.String(6), nullable=True))
    # No permitir que una devolución ya registrada pueda volver a cobrarse.
    op.execute("UPDATE reembolso SET finalizado=true WHERE estado_solicitud='aprobado' AND (reembolsado_en IS NOT NULL OR estado_legacy='completado')")
    # Compatibilidad para aprobaciones antiguas que todavía no registraban una devolución.
    # Las aprobaciones nuevas generan su código con secrets en la aplicación.
    op.execute("UPDATE reembolso SET codigo=LPAD(FLOOR(random()*1000000)::integer::text,6,'0') WHERE estado_solicitud='aprobado' AND NOT finalizado")
    op.create_check_constraint('ck_reembolso_codigo', 'reembolso', "codigo IS NULL OR codigo ~ '^[0-9]{6}$'")
    op.create_check_constraint('ck_reembolso_finalizado', 'reembolso', "NOT finalizado OR estado_solicitud='aprobado'")


def downgrade():
    if op.get_bind().execute(sa.text('SELECT EXISTS(SELECT 1 FROM reembolso WHERE codigo IS NOT NULL)')).scalar():
        raise RuntimeError('Conserva los códigos y las finalizaciones antes de revertir esta migración.')
    op.drop_constraint('ck_reembolso_finalizado', 'reembolso', type_='check')
    op.drop_constraint('ck_reembolso_codigo', 'reembolso', type_='check')
    op.drop_column('reembolso', 'codigo')
    op.drop_column('reembolso', 'finalizado')
