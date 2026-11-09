"""Reprogramación única y avisos durables de cambios del pedido."""
from alembic import op
import sqlalchemy as sa

revision = 'f29c01ad673e'
down_revision = 'e17c52a940bd'
branch_labels = depends_on = None

# Conservar los identificadores existentes mantiene válidos los cursores de lectura del personal.
def upgrade():
    op.add_column('ordenes_pedido', sa.Column('reprogramado_en', sa.DateTime(timezone=True)))
    op.add_column('avisos_pedido', sa.Column('tipo', sa.String(16), nullable=False, server_default=sa.text("'nuevo'")))
    for tabla in ['avisos_pedido', 'avisos_pedido_listo']:
        for restriccion in sa.inspect(op.get_bind()).get_unique_constraints(tabla):
            if restriccion['column_names'] == ['pedido_id']:
                op.drop_constraint(restriccion['name'], tabla, type_='unique')
    op.create_unique_constraint('uq_aviso_pedido_tipo', 'avisos_pedido', ['pedido_id', 'tipo'])
    op.create_check_constraint('ck_aviso_pedido_tipo', 'avisos_pedido', "tipo IN ('nuevo', 'cancelado', 'reprogramado')")
    op.create_index('ix_avisos_pedido_listo_pedido_id', 'avisos_pedido_listo', ['pedido_id'])

def downgrade():
    db = op.get_bind()
    if db.execute(sa.text("SELECT EXISTS(SELECT 1 FROM avisos_pedido WHERE tipo <> 'nuevo') OR EXISTS(SELECT 1 FROM ordenes_pedido WHERE reprogramado_en IS NOT NULL) OR EXISTS(SELECT 1 FROM avisos_pedido_listo GROUP BY pedido_id HAVING count(*) > 1)")).scalar():
        raise RuntimeError('Conserva las reprogramaciones y los avisos repetidos antes de revertir.')
    op.drop_index('ix_avisos_pedido_listo_pedido_id', table_name='avisos_pedido_listo')
    op.drop_constraint('ck_aviso_pedido_tipo', 'avisos_pedido', type_='check')
    op.drop_constraint('uq_aviso_pedido_tipo', 'avisos_pedido', type_='unique')
    op.create_unique_constraint('avisos_pedido_pedido_id_key', 'avisos_pedido', ['pedido_id'])
    op.create_unique_constraint('avisos_pedido_listo_pedido_id_key', 'avisos_pedido_listo', ['pedido_id'])
    op.drop_column('avisos_pedido', 'tipo')
    op.drop_column('ordenes_pedido', 'reprogramado_en')
