"""Fechas persistentes y señales de las agendas de pedidos y correo."""
from alembic import op
import sqlalchemy as sa

revision = 'f92b14c607de'
down_revision = 'f8d20a731b46'
branch_labels = depends_on = None


def upgrade():
    op.add_column('ordenes_pedido', sa.Column('proximo_recordatorio_en', sa.DateTime(timezone=True), nullable=True))
    op.add_column('ordenes_pedido', sa.Column('proximo_vencimiento_en', sa.DateTime(timezone=True), nullable=True))
    op.add_column('notificaciones', sa.Column('proximo_intento_en', sa.DateTime(timezone=True), nullable=True, server_default=sa.func.now()))
    op.create_index('ix_pedidos_proximo_recordatorio', 'ordenes_pedido', ['proximo_recordatorio_en'])
    op.create_index('ix_pedidos_proximo_vencimiento', 'ordenes_pedido', ['proximo_vencimiento_en'])
    op.create_index('ix_notificaciones_agenda', 'notificaciones', ['tipo', 'estado', 'proximo_intento_en'])
    op.execute("""CREATE INDEX ix_notificaciones_pedido_contexto ON notificaciones ((contexto->>'pedido'))
        WHERE tipo='pedido_recordatorio' AND estado IN ('pendiente','fallido') AND intentos<5""")
    op.execute("""
        CREATE FUNCTION fecha_revision_pedido(estado text, programada timestamptz, retiro timestamptz,
            prorroga timestamptz, entrega timestamptz, cancelacion timestamptz)
        RETURNS timestamptz LANGUAGE sql IMMUTABLE AS $$
            SELECT CASE WHEN estado IN ('pendiente','listo','prorroga') AND programada IS NOT NULL
                AND entrega IS NULL AND cancelacion IS NULL
                THEN to_timestamp(ceil(extract(epoch FROM
                    CASE WHEN estado='prorroga' THEN prorroga ELSE least(retiro,prorroga) END)/600)*600)
                ELSE NULL END
        $$
    """)
    op.execute("""
        UPDATE ordenes_pedido SET proximo_vencimiento_en=fecha_revision_pedido(
            estado_pedido,fecha_programada,limite_retiro,limite_prorroga,entregado_en,cancelado_en),
            proximo_recordatorio_en=CASE WHEN estado_pedido IN ('listo','prorroga') AND listo_en IS NOT NULL
                AND limite_retiro IS NOT NULL AND limite_prorroga>now() AND entregado_en IS NULL AND cancelado_en IS NULL
                THEN now() ELSE NULL END
    """)
    op.execute("UPDATE notificaciones SET proximo_intento_en=NULL WHERE estado='enviado' OR intentos>=5")
    op.execute("""
        CREATE FUNCTION planificar_agenda_pedido() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE revisar boolean;
        BEGIN
            IF TG_OP='INSERT' THEN
                revisar := true;
            ELSE
                revisar := ROW(NEW.estado_pedido,NEW.fecha_programada,NEW.listo_en,NEW.limite_retiro,
                    NEW.limite_prorroga,NEW.entregado_en,NEW.cancelado_en) IS DISTINCT FROM
                    ROW(OLD.estado_pedido,OLD.fecha_programada,OLD.listo_en,OLD.limite_retiro,
                    OLD.limite_prorroga,OLD.entregado_en,OLD.cancelado_en);
            END IF;
            IF NEW.estado_pedido NOT IN ('pendiente','listo','prorroga') OR NEW.fecha_programada IS NULL
                OR NEW.entregado_en IS NOT NULL OR NEW.cancelado_en IS NOT NULL THEN
                NEW.proximo_vencimiento_en := NULL;
            ELSIF revisar THEN
                NEW.proximo_vencimiento_en := fecha_revision_pedido(NEW.estado_pedido,NEW.fecha_programada,
                    NEW.limite_retiro,NEW.limite_prorroga,NEW.entregado_en,NEW.cancelado_en);
            END IF;
            IF NEW.estado_pedido NOT IN ('listo','prorroga') OR NEW.listo_en IS NULL
                OR NEW.limite_retiro IS NULL OR NEW.limite_prorroga IS NULL
                OR NEW.entregado_en IS NOT NULL OR NEW.cancelado_en IS NOT NULL THEN
                NEW.proximo_recordatorio_en := NULL;
            ELSIF TG_OP='INSERT' THEN
                NEW.proximo_recordatorio_en := coalesce(NEW.proximo_recordatorio_en,now());
            ELSIF ROW(NEW.listo_en,NEW.limite_retiro,NEW.limite_prorroga) IS DISTINCT FROM
                      ROW(OLD.listo_en,OLD.limite_retiro,OLD.limite_prorroga)
                OR OLD.estado_pedido NOT IN ('listo','prorroga') THEN
                -- Preparar ya puede haber encolado el aviso inicial y calculado el siguiente.
                IF NEW.proximo_recordatorio_en IS NOT DISTINCT FROM OLD.proximo_recordatorio_en THEN
                    NEW.proximo_recordatorio_en := now();
                END IF;
            END IF;
            RETURN NEW;
        END $$
    """)
    op.execute("""CREATE TRIGGER planificar_agenda_pedido BEFORE INSERT OR UPDATE ON ordenes_pedido
        FOR EACH ROW EXECUTE FUNCTION planificar_agenda_pedido()""")
    op.execute("""
        CREATE FUNCTION notificar_agenda_pedido() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE correos boolean; vencimientos boolean;
        BEGIN
            IF TG_OP='INSERT' THEN
                correos := NEW.proximo_recordatorio_en IS NOT NULL;
                vencimientos := NEW.proximo_vencimiento_en IS NOT NULL;
            ELSE
                correos := NEW.proximo_recordatorio_en IS DISTINCT FROM OLD.proximo_recordatorio_en;
                vencimientos := NEW.proximo_vencimiento_en IS DISTINCT FROM OLD.proximo_vencimiento_en;
                IF ROW(NEW.estado_pedido,NEW.listo_en,NEW.entregado_en,NEW.cancelado_en) IS DISTINCT FROM
                   ROW(OLD.estado_pedido,OLD.listo_en,OLD.entregado_en,OLD.cancelado_en) THEN
                    -- Mismo bloqueo pedido -> aviso que el emisor: un rollback no invalida ni publica.
                    UPDATE notificaciones SET estado='fallido',intentos=5,proximo_intento_en=NULL,error='Aviso fuera de vigencia.'
                    WHERE tipo='pedido_recordatorio' AND contexto->>'pedido'=NEW.id::text
                        AND estado IN ('pendiente','fallido') AND intentos<5
                        AND (NEW.estado_pedido NOT IN ('listo','prorroga') OR NEW.entregado_en IS NOT NULL
                            OR NEW.cancelado_en IS NOT NULL OR NEW.listo_en IS NULL
                            OR (contexto->>'ciclo')::timestamptz IS DISTINCT FROM NEW.listo_en);
                END IF;
            END IF;
            IF correos THEN
                PERFORM pg_notify('electrofacil_pedidos',json_build_object('tipo','actualizado','recurso','agenda_correos')::text);
            END IF;
            IF vencimientos THEN
                PERFORM pg_notify('electrofacil_pedidos',json_build_object('tipo','actualizado','recurso','agenda_vencimientos')::text);
            END IF;
            RETURN NEW;
        END $$
    """)
    op.execute("""CREATE TRIGGER notificar_agenda_pedido AFTER INSERT OR UPDATE ON ordenes_pedido
        FOR EACH ROW EXECUTE FUNCTION notificar_agenda_pedido()""")
    op.execute("""
        CREATE FUNCTION notificar_agenda_correo() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE avisar boolean;
        BEGIN
            IF TG_OP='INSERT' THEN
                avisar := NEW.tipo IN ('pedido_recordatorio','reembolso_decision','pago_aprobado')
                    AND NEW.estado IN ('pendiente','fallido') AND NEW.intentos<5;
            ELSIF TG_OP='DELETE' THEN
                avisar := OLD.tipo IN ('pedido_recordatorio','reembolso_decision','pago_aprobado')
                    AND OLD.estado IN ('pendiente','fallido') AND OLD.intentos<5;
            ELSE
                avisar := (NEW.tipo IN ('pedido_recordatorio','reembolso_decision','pago_aprobado')
                        OR OLD.tipo IN ('pedido_recordatorio','reembolso_decision','pago_aprobado'))
                    AND ROW(NEW.tipo,NEW.estado,NEW.intentos,NEW.proximo_intento_en) IS DISTINCT FROM
                        ROW(OLD.tipo,OLD.estado,OLD.intentos,OLD.proximo_intento_en);
            END IF;
            IF avisar THEN
                PERFORM pg_notify('electrofacil_pedidos',json_build_object('tipo','actualizado','recurso','agenda_correos')::text);
            END IF;
            RETURN NULL;
        END $$
    """)
    op.execute("""CREATE TRIGGER notificar_agenda_correo AFTER INSERT OR UPDATE OR DELETE ON notificaciones
        FOR EACH ROW EXECUTE FUNCTION notificar_agenda_correo()""")


def downgrade():
    for funcion, tabla in [('notificar_agenda_correo','notificaciones'),
                           ('notificar_agenda_pedido','ordenes_pedido'),('planificar_agenda_pedido','ordenes_pedido')]:
        op.execute(f'DROP TRIGGER {funcion} ON {tabla}')
        op.execute(f'DROP FUNCTION {funcion}()')
    op.execute('DROP FUNCTION fecha_revision_pedido(text,timestamptz,timestamptz,timestamptz,timestamptz,timestamptz)')
    op.drop_index('ix_notificaciones_pedido_contexto', table_name='notificaciones')
    op.drop_index('ix_notificaciones_agenda', table_name='notificaciones')
    op.drop_index('ix_pedidos_proximo_recordatorio', table_name='ordenes_pedido')
    op.drop_index('ix_pedidos_proximo_vencimiento', table_name='ordenes_pedido')
    op.drop_column('notificaciones','proximo_intento_en')
    op.drop_column('ordenes_pedido','proximo_recordatorio_en')
    op.drop_column('ordenes_pedido','proximo_vencimiento_en')
