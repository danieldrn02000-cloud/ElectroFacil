"""Stock de referencia en unidades y porcentaje informativo."""
from alembic import op
import sqlalchemy as sa
revision = 'f82ac7069d14'
down_revision = 'e42b0c916ad8'
branch_labels = None
depends_on = None

# Los umbrales anteriores fraccionarios se redondean hacia abajo, sin recalcularlos desde stock.
def upgrade():
    op.drop_constraint('ck_productos_porcentaje_escasez', 'productos', type_='check')
    op.alter_column('productos', 'stock_referencia', type_=sa.Integer(), postgresql_using='floor(stock_referencia)::integer')
    op.alter_column('productos', 'porcentaje_escasez', type_=sa.Numeric(14, 2))
    op.execute('UPDATE productos SET porcentaje_escasez = CASE WHEN stock_fisico > 0 THEN round(stock_referencia::numeric * 100 / stock_fisico, 2) ELSE 0 END')
    op.create_check_constraint('ck_productos_porcentaje_escasez', 'productos', 'porcentaje_escasez >= 0')

def downgrade():
    if op.get_bind().execute(sa.text('SELECT count(*) FROM productos WHERE stock_referencia > 999.99 OR porcentaje_escasez > 100')).scalar():
        raise RuntimeError('Hay referencias o porcentajes que el esquema anterior no admite.')
    op.drop_constraint('ck_productos_porcentaje_escasez', 'productos', type_='check')
    op.alter_column('productos', 'stock_referencia', type_=sa.Numeric(5, 2))
    op.alter_column('productos', 'porcentaje_escasez', type_=sa.Numeric(5, 2))
    op.create_check_constraint('ck_productos_porcentaje_escasez', 'productos', 'porcentaje_escasez >= 0 AND porcentaje_escasez <= 100')
