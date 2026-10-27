"""Restringir sesiones a cliente y personal, conservando el historial revocado."""

from alembic import op


# Cadena de revisiones: completar el cambio tras la revisión anterior vacía.
revision = "b7d91a2c4e60"
down_revision = "fdb0c6a66c66"
branch_labels = None
depends_on = None


# Datos y restricción: retirar sesiones antiguas sin convertirlas en accesos vigentes.
def upgrade() -> None:
    op.drop_constraint("ck_sesiones_usuarios_0", "sesiones_usuarios", type_="check")
    op.execute("""
        UPDATE sesiones_usuarios AS s
        SET revocado_en = COALESCE(s.revocado_en, CURRENT_TIMESTAMP),
            tipo_sesion = CASE WHEN u.rol = 'cliente' THEN 'cliente' ELSE 'personal' END
        FROM usuarios AS u
        WHERE s.usuario_registro = u.registro AND s.tipo_sesion = 'temporal'
    """)
    op.create_check_constraint(
        "ck_sesiones_usuarios_0", "sesiones_usuarios",
        "tipo_sesion IN ('personal','cliente')",
    )


# Revertir el esquema no reactiva sesiones ni reconstruye tipos históricos.
def downgrade() -> None:
    op.drop_constraint("ck_sesiones_usuarios_0", "sesiones_usuarios", type_="check")
    op.create_check_constraint(
        "ck_sesiones_usuarios_0", "sesiones_usuarios",
        "tipo_sesion IN ('personal','temporal','cliente')",
    )
