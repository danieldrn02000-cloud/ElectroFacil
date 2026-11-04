"""Añadir vencimiento de suspensiones y contexto para avisos administrativos."""
from alembic import op
import sqlalchemy as sa

revision = "d891e3a720f6"
down_revision = "c7e92a8164b0"
branch_labels = None
depends_on = None


# No se cambian estados existentes; una suspensión antigua sin fecha requiere anulación manual.
def upgrade():
    op.add_column("usuarios", sa.Column("suspendido_hasta", sa.Date(), nullable=True))
    op.create_check_constraint("ck_usuario_fecha_suspension", "usuarios", "suspendido_hasta IS NULL OR estado = 'suspendido'")
    op.add_column("notificaciones", sa.Column("contexto", sa.JSON(), nullable=True))


def downgrade():
    # No perder fechas o motivos administrativos al volver a un esquema que no puede conservarlos.
    conexion = op.get_bind()
    if conexion.execute(sa.text("SELECT count(*) FROM usuarios WHERE suspendido_hasta IS NOT NULL")).scalar():
        raise RuntimeError("Resuelve las suspensiones con fecha antes de quitar suspendido_hasta.")
    if conexion.execute(sa.text("SELECT count(*) FROM notificaciones WHERE contexto IS NOT NULL")).scalar():
        raise RuntimeError("Conserva los contextos de avisos administrativos antes del downgrade.")
    op.drop_column("notificaciones", "contexto")
    op.drop_constraint("ck_usuario_fecha_suspension", "usuarios", type_="check")
    op.drop_column("usuarios", "suspendido_hasta")
