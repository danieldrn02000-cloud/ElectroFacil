"""Separar códigos de registro, alta administrativa y recuperación de contraseña."""
from alembic import op
import sqlalchemy as sa

revision = "c7e92a8164b0"
down_revision = "a6d4b219e730"
branch_labels = None
depends_on = None


# Los registros y códigos actuales conservan el propósito original mediante el default.
def upgrade():
    op.add_column("registros_pendientes", sa.Column("proposito", sa.String(30), nullable=False, server_default="registro"))
    op.add_column("registros_pendientes", sa.Column("actor_registro", sa.Integer(), sa.ForeignKey("usuarios.registro", name="fk_pendiente_actor")))
    op.add_column("registros_pendientes", sa.Column("verificado_en", sa.DateTime(timezone=True)))
    op.add_column("registros_pendientes", sa.Column("recuperacion_hash", sa.String(64)))
    op.add_column("registros_pendientes", sa.Column("recuperacion_expira_en", sa.DateTime(timezone=True)))
    for restriccion in sa.inspect(op.get_bind()).get_unique_constraints("registros_pendientes"):
        if restriccion["column_names"] in (["registro"], ["correo"]):
            op.drop_constraint(restriccion["name"], "registros_pendientes", type_="unique")
    op.create_unique_constraint("uq_pendiente_registro_proposito", "registros_pendientes", ["registro", "proposito"])
    op.create_unique_constraint("uq_pendiente_recuperacion", "registros_pendientes", ["recuperacion_hash"])
    op.create_check_constraint("ck_pendiente_proposito", "registros_pendientes", "proposito IN ('registro', 'alta_usuario', 'recuperar_password')")


def downgrade():
    # No descartar solicitudes ni autorizaciones de los nuevos flujos automáticamente.
    if op.get_bind().execute(sa.text("SELECT count(*) FROM registros_pendientes WHERE proposito <> 'registro'")).scalar():
        raise RuntimeError("Resuelve o conserva las solicitudes administrativas y de recuperación antes del downgrade.")
    op.drop_constraint("ck_pendiente_proposito", "registros_pendientes", type_="check")
    op.drop_constraint("uq_pendiente_recuperacion", "registros_pendientes", type_="unique")
    op.drop_constraint("uq_pendiente_registro_proposito", "registros_pendientes", type_="unique")
    op.create_unique_constraint("registros_pendientes_registro_key", "registros_pendientes", ["registro"])
    op.create_unique_constraint("registros_pendientes_correo_key", "registros_pendientes", ["correo"])
    for columna in ["recuperacion_expira_en", "recuperacion_hash", "verificado_en", "actor_registro", "proposito"]:
        op.drop_column("registros_pendientes", columna)
