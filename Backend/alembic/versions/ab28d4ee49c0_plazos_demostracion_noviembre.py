"""Reprograma la agenda de los pedidos listos durante el despliegue de la demostración."""
from alembic import op

revision = 'ab28d4ee49c0'
down_revision = 'fb410d6e9a72'
branch_labels = depends_on = None


def upgrade():
    # Los triggers existentes recalculan y notifican las agendas al cambiar los límites.
    op.execute("""
        UPDATE ordenes_pedido
        SET limite_retiro = listo_en + INTERVAL '24 hours',
            limite_prorroga = listo_en + INTERVAL '48 hours'
        WHERE now() >= TIMESTAMPTZ '2026-11-27 18:00:00-06:00'
            AND now() < TIMESTAMPTZ '2026-11-30 00:00:00-06:00'
            AND estado_pedido = 'listo' AND listo_en IS NOT NULL
            AND fecha_programada IS NOT NULL
            AND entregado_en IS NULL AND cancelado_en IS NULL
            AND (limite_retiro, limite_prorroga) IS DISTINCT FROM
                (listo_en + INTERVAL '24 hours', listo_en + INTERVAL '48 hours')
    """)


def downgrade():
    # Los límites ya comunicados y las transiciones ejecutadas se conservan.
    pass
