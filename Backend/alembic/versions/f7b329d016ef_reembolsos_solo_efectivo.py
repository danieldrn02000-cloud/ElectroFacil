"""Pasar las devoluciones en línea sin ejecutar al cobro presencial con código."""
import secrets
from alembic import op
import sqlalchemy as sa

revision = 'f7b329d016ef'
down_revision = 'f6a218c905de'
branch_labels = depends_on = None


def upgrade():
    db=op.get_bind()
    solicitudes=db.execute(sa.text("""
        SELECT r.id,r.pedido_id,r.estado_solicitud,r.codigo,r.importe,u.registro,u.correo
        FROM reembolso r LEFT JOIN ordenes_pedido p ON p.id=r.pedido_id
        LEFT JOIN usuarios u ON u.registro=p.registro_usuario
        WHERE r.metodo_devolucion='en_linea' AND NOT r.finalizado
          AND r.reembolsado_en IS NULL AND r.mercadopago_refund_id IS NULL
          AND r.estado_solicitud IN ('pendiente','aprobado')
        ORDER BY r.id FOR UPDATE OF r
    """)).mappings().all()
    notificaciones=sa.table('notificaciones', sa.column('usuario_registro'),sa.column('tipo'),
        sa.column('destinatario'),sa.column('clave_evento'),sa.column('contexto',sa.JSON()),
        sa.column('estado'),sa.column('intentos'))
    for r in solicitudes:
        codigo=r['codigo'] or (f'{secrets.randbelow(1000000):06d}' if r['estado_solicitud']=='aprobado' else None)
        db.execute(sa.text("UPDATE reembolso SET metodo_devolucion='efectivo',codigo=:codigo WHERE id=:id"),{'codigo':codigo,'id':r['id']})
        if r['estado_solicitud']=='aprobado' and r['correo']:
            db.execute(sa.text("""UPDATE notificaciones SET estado='fallido',intentos=5,
                error='Sustituido por aviso de devolución en efectivo.'
                WHERE clave_evento=:clave AND estado IN ('pendiente','fallido')"""),{'clave':f'reembolso-decision:{r["id"]}'})
            texto=(f'Tu solicitud de reembolso #{r["id"]} del pedido #{r["pedido_id"]} está aprobada por ${r["importe"]:.2f} MXN. '
                   f'La devolución se realizará en efectivo. Pasa a mostrador y muestra tu código de seis dígitos: {codigo}. '
                   'Si ya recibiste tu devolución, no necesitas realizar otra gestión.')
            db.execute(notificaciones.insert().values(usuario_registro=r['registro'],tipo='reembolso_decision',
                destinatario=r['correo'],clave_evento=f'reembolso-efectivo:{r["id"]}',estado='pendiente',intentos=0,
                contexto={'reembolso':r['id'],'asunto':f'Reembolso #{r["id"]}: cobro en efectivo','texto':texto}))


def downgrade():
    raise RuntimeError('Esta política cambia autorizaciones de cobro y correos: conserva esos datos antes de volver a la política anterior.')
