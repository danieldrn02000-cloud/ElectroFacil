"""Agenda persistente y señales para conciliación y revocación, sin sondeo ocioso."""
from alembic import op
import sqlalchemy as sa

revision = 'f8d20a731b46'
down_revision = 'f7b329d016ef'
branch_labels = depends_on = None


def upgrade():
    #columnas de proxima revision e intentos de conciliacion
    op.add_column('intentos_checkout', sa.Column('proxima_revision_en', sa.DateTime(timezone=True), nullable=True))
    op.add_column('intentos_checkout', sa.Column('intentos_conciliacion', sa.Integer(), server_default='0', nullable=False))

    #Todos los intentos cuyo estado sea cancelando reciben now como proxima revision
    op.execute("UPDATE intentos_checkout SET proxima_revision_en=now() WHERE estado='cancelando'")

    #indica para cancelar sin sondeo ineficiente
    op.create_index('ix_checkout_cancelaciones_agenda', 'intentos_checkout', ['estado', 'proxima_revision_en'])
   
    #busca cancelaciones pendientes cuya revisión ya llegó
    #Después prepara la fecha de próxima revisión, si el intento está cancelado, establece proxima revisión
    # si el estadao es no es cancelado, limpia esa fecha 
    op.execute("""
        CREATE FUNCTION planificar_cancelacion_checkout() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NEW.estado = 'cancelando' THEN 
                IF TG_OP = 'INSERT' THEN
                    NEW.proxima_revision_en := COALESCE(NEW.proxima_revision_en, now());
                ELSIF OLD.estado IS DISTINCT FROM NEW.estado OR NEW.proxima_revision_en IS NULL THEN
                    NEW.proxima_revision_en := COALESCE(NEW.proxima_revision_en, now());
                END IF;
            ELSE
                NEW.proxima_revision_en := NULL;
            END IF;
            RETURN NEW;
        END $$
    """)

    op.execute("""CREATE TRIGGER planificar_cancelacion_checkout
        BEFORE INSERT OR UPDATE ON intentos_checkout
        FOR EACH ROW EXECUTE FUNCTION planificar_cancelacion_checkout()""")

    #TRIGGER DE NOTIFICAR CANCELACION CHECKOUT
    #Envia un aviso para que se actualize la agende de cancelaciones. Lo hace cuando se crea un intento en estado cancelado,
    #cuando entrega o sale de este estado, o caundo cambia su fecha de revisión o el contador de conciliciaciones
    op.execute("""
        CREATE FUNCTION notificar_cancelacion_checkout() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP = 'INSERT' THEN
                IF NEW.estado <> 'cancelando' THEN RETURN NEW; END IF;
            ELSIF (OLD.estado <> 'cancelando' AND NEW.estado <> 'cancelando') OR
                  (OLD.estado IS NOT DISTINCT FROM NEW.estado AND
                   OLD.proxima_revision_en IS NOT DISTINCT FROM NEW.proxima_revision_en AND
                   OLD.intentos_conciliacion IS NOT DISTINCT FROM NEW.intentos_conciliacion) THEN
                RETURN NEW;
            END IF;
            PERFORM pg_notify('electrofacil_pedidos', json_build_object(
                'tipo','actualizado','recurso','cancelaciones_checkout','intento',NEW.id)::text);
            RETURN NEW;
        END $$
    """)
    op.execute("""CREATE TRIGGER notificar_cancelacion_checkout
        AFTER INSERT OR UPDATE ON intentos_checkout
        FOR EACH ROW EXECUTE FUNCTION notificar_cancelacion_checkout()""")

    #TRIGGER
    #avisa sobre sesiones eliminados y sobre cambios en revocado en, expira en, token hash o usuario registro, otros campos no generan aviso.
    op.execute("""
        CREATE FUNCTION notificar_revocacion_sesion() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF TG_OP = 'DELETE' THEN
                PERFORM pg_notify('electrofacil_pedidos', json_build_object(
                    'tipo','actualizado','recurso','sesiones','sesion_id',OLD.id)::text);
                RETURN OLD;
            END IF;
            IF NEW.revocado_en IS DISTINCT FROM OLD.revocado_en OR NEW.expira_en IS DISTINCT FROM OLD.expira_en
            OR NEW.token_hash IS DISTINCT FROM OLD.token_hash OR NEW.usuario_registro IS DISTINCT FROM OLD.usuario_registro THEN
                PERFORM pg_notify('electrofacil_pedidos', json_build_object(
                    'tipo','actualizado','recurso','sesiones','sesion_id',NEW.id)::text);
            END IF;
            RETURN NEW;
        END $$
    """)
    op.execute("""CREATE TRIGGER notificar_revocacion_sesion
        AFTER UPDATE OR DELETE ON sesiones_usuarios
        FOR EACH ROW EXECUTE FUNCTION notificar_revocacion_sesion()""")

    #avisa cuando cambia el rol o el estado de un usuario.
    op.execute("""
        CREATE FUNCTION notificar_cambio_acceso_usuario() RETURNS trigger LANGUAGE plpgsql AS $$
        BEGIN
            IF NEW.rol IS DISTINCT FROM OLD.rol OR NEW.estado IS DISTINCT FROM OLD.estado THEN
                PERFORM pg_notify('electrofacil_pedidos', json_build_object(
                    'tipo','actualizado','recurso','sesiones','registro',NEW.registro)::text);
            END IF;
            RETURN NEW;
        END $$
    """)
    op.execute("""CREATE TRIGGER notificar_cambio_acceso_usuario
        AFTER UPDATE ON usuarios
        FOR EACH ROW EXECUTE FUNCTION notificar_cambio_acceso_usuario()""")


def downgrade():
    for nombre, tabla in [('notificar_cambio_acceso_usuario', 'usuarios'),
                          ('notificar_revocacion_sesion', 'sesiones_usuarios'),
                          ('notificar_cancelacion_checkout', 'intentos_checkout'),
                          ('planificar_cancelacion_checkout', 'intentos_checkout')]:
        op.execute(f'DROP TRIGGER {nombre} ON {tabla}')
        op.execute(f'DROP FUNCTION {nombre}()')
    op.drop_index('ix_checkout_cancelaciones_agenda', table_name='intentos_checkout')
    op.drop_column('intentos_checkout', 'intentos_conciliacion')
    op.drop_column('intentos_checkout', 'proxima_revision_en')
