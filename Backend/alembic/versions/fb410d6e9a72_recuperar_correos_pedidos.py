"""Señal de confirmación de pedido y recuperación de ciclos invalidados por zona horaria."""
from alembic import op

revision = 'fb410d6e9a72'
down_revision = 'fa30d61529e4'
branch_labels = depends_on = None

#Esta migracion recupera recordatorios de pedidos inválidos por cambios en el horario y vuelve a ativar la señal para enviarlos
#Esta función postgres se crea para avisa ra procesos escuahdores sobres cambios en la agenda de correos
#Reactiva ciertos recordatorios marcados como fallidos
def funcion(tipos):
    return f"""
        CREATE OR REPLACE FUNCTION notificar_agenda_correo() RETURNS trigger LANGUAGE plpgsql AS $$
        DECLARE avisar boolean;
        BEGIN
            IF TG_OP='INSERT' THEN
                avisar := NEW.tipo IN ({tipos}) AND NEW.estado IN ('pendiente','fallido') AND NEW.intentos<5;
            ELSIF TG_OP='DELETE' THEN
                avisar := OLD.tipo IN ({tipos}) AND OLD.estado IN ('pendiente','fallido') AND OLD.intentos<5;
            ELSE
                avisar := (NEW.tipo IN ({tipos}) OR OLD.tipo IN ({tipos}))
                    AND ROW(NEW.tipo,NEW.estado,NEW.intentos,NEW.proximo_intento_en) IS DISTINCT FROM
                        ROW(OLD.tipo,OLD.estado,OLD.intentos,OLD.proximo_intento_en);
            END IF;
            IF avisar THEN
                PERFORM pg_notify('electrofacil_pedidos',json_build_object('tipo','actualizado','recurso','agenda_correos')::text);
            END IF;
            RETURN NULL;
        END $$
    """


def upgrade():
    op.execute(funcion("'pedido_creado','pedido_recordatorio','reembolso_decision','pago_aprobado'"))
    #se buscan filas que cumplan con las siguientes conidicioes:
    #fallaron exacemtanete despues de cinco intentos
    #su error fue "aviso fuera de vigencia"
    #Nunca tuvierona una fecha de ultimo intento
    #el ciclo guardado coincicde con listo en
    #el pedido esta listo o en prorroga
    #todavia no se ha entregado ni cancelado
    #tiene limites de retiro y prorroga viegentes
    #luego asigna estado "pendiente", intentos =0, proximo_intento_en = now() y error = null
    op.execute("""
        UPDATE notificaciones n SET estado='pendiente',intentos=0,proximo_intento_en=now(),error=NULL
        FROM ordenes_pedido p
        WHERE n.tipo='pedido_recordatorio' AND n.estado='fallido' AND n.intentos=5
            AND n.error='Aviso fuera de vigencia.' AND n.ultimo_intento_en IS NULL
            AND n.contexto->>'pedido'=p.id::text
            AND (n.contexto->>'ciclo')::timestamptz=p.listo_en
            AND p.estado_pedido IN ('listo','prorroga') AND p.entregado_en IS NULL AND p.cancelado_en IS NULL
            AND p.limite_retiro IS NOT NULL AND p.limite_prorroga>now()
            AND split_part(n.clave_evento,':',array_length(string_to_array(n.clave_evento,':'),1))=
                CASE WHEN now()>=p.limite_prorroga-interval '2 hours' THEN 'final'
                     WHEN now()>=greatest(p.listo_en+interval '24 hours',p.limite_retiro) THEN 'prorroga'
                     WHEN now()>=p.listo_en+interval '1 hour' THEN 'hora' ELSE 'listo' END
            AND NOT EXISTS (SELECT 1 FROM notificaciones otra
                WHERE otra.id<>n.id AND otra.tipo='pedido_recordatorio'
                    AND otra.contexto->>'pedido'=p.id::text
                    AND (otra.contexto->>'ciclo')::timestamptz=p.listo_en
                    AND substring(otra.clave_evento FROM '[^:]+$')=substring(n.clave_evento FROM '[^:]+$')
                    AND (otra.estado='enviado' OR (otra.estado IN ('pendiente','fallido') AND otra.intentos<5)))
    """)


def downgrade():
    op.execute(funcion("'pedido_recordatorio','reembolso_decision','pago_aprobado'"))
