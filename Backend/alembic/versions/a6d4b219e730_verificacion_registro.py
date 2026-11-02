"""Verificar correo antes del alta de cliente y permitir notificaciones previas."""
from alembic import op
import sqlalchemy as sa

revision='a6d4b219e730'
down_revision='f1a8c394b620'
branch_labels=None
depends_on=None


def upgrade():
    op.alter_column('notificaciones','usuario_registro',existing_type=sa.Integer(),nullable=True)
    op.create_table('registros_pendientes',
        sa.Column('id',sa.String(36),primary_key=True),
        sa.Column('registro',sa.Integer(),nullable=False,unique=True),
        sa.Column('correo',sa.String(254),nullable=False,unique=True),
        sa.Column('datos',sa.JSON(),nullable=False),
        sa.Column('token_hash',sa.String(64),nullable=False,unique=True),
        sa.Column('codigo_hash',sa.String(64),nullable=False),
        sa.Column('expira_en',sa.DateTime(timezone=True),nullable=False),
        sa.Column('ultimo_envio_en',sa.DateTime(timezone=True),nullable=False),
        sa.Column('ventana_en',sa.DateTime(timezone=True),nullable=False),
        sa.Column('envios',sa.Integer(),nullable=False),
        sa.Column('intentos',sa.Integer(),nullable=False),
        sa.Column('bloqueado_hasta',sa.DateTime(timezone=True)),
        sa.Column('consumido_en',sa.DateTime(timezone=True)),
        sa.CheckConstraint('intentos BETWEEN 0 AND 5 AND envios BETWEEN 0 AND 5',name='ck_registro_limites'))


def downgrade():
    # No eliminar notificaciones anónimas para forzar un NOT NULL: pedir limpieza explícita.
    conexion=op.get_bind()
    if conexion.execute(sa.text('SELECT count(*) FROM notificaciones WHERE usuario_registro IS NULL')).scalar():
        raise RuntimeError('Existen notificaciones previas al registro sin usuario. Conservarlas o resolverlas antes del downgrade.')
    op.drop_table('registros_pendientes')
    op.alter_column('notificaciones','usuario_registro',existing_type=sa.Integer(),nullable=False)
