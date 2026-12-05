"""Notificar cambios de disponibilidad después de confirmar el inventario."""

from alembic import op


revision = 'a9b4cf61e823'
down_revision = 'bc54ad9837f1'
branch_labels = None
depends_on = None


def upgrade():
    op.execute("""
        CREATE FUNCTION electrofacil_notificar_stock() RETURNS trigger
        LANGUAGE plpgsql AS $$
        BEGIN
            -- PostgreSQL agrupa las notificaciones idénticas de una transacción.
            PERFORM pg_notify('electrofacil_pedidos', '{"tipo":"actualizado","recurso":"stock"}');
            RETURN NEW;
        END;
        $$
    """)
    op.execute("""
        CREATE TRIGGER electrofacil_stock_actualizado
        AFTER UPDATE OF stock_disponible, stock_referencia ON productos FOR EACH ROW
        WHEN (OLD.stock_disponible IS DISTINCT FROM NEW.stock_disponible
            OR OLD.stock_referencia IS DISTINCT FROM NEW.stock_referencia)
        EXECUTE FUNCTION electrofacil_notificar_stock()
    """)
    op.execute("""
        CREATE TRIGGER electrofacil_stock_nuevo
        AFTER INSERT ON productos FOR EACH ROW EXECUTE FUNCTION electrofacil_notificar_stock()
    """)


def downgrade():
    op.execute('DROP TRIGGER electrofacil_stock_nuevo ON productos')
    op.execute('DROP TRIGGER electrofacil_stock_actualizado ON productos')
    op.execute('DROP FUNCTION electrofacil_notificar_stock()')
