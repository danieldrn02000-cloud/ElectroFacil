"""Crear sugerencias anónimas sin datos del remitente."""

from alembic import op
import sqlalchemy as sa


# Nueva revisión sobre el esquema de productos actual.
revision = "e8c71d40a932"
down_revision = "d2f6a9c84031"
branch_labels = None
depends_on = None


def upgrade() -> None:
    op.create_table(
        "sugerencias",
        sa.Column("id", sa.Integer(), autoincrement=True, nullable=False),
        sa.Column("opinion", sa.Text(), nullable=False),
        sa.Column("fecha", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.CheckConstraint("char_length(btrim(opinion)) BETWEEN 1 AND 5000", name="ck_sugerencias_opinion"),
        sa.PrimaryKeyConstraint("id"),
    )
    op.create_index("ix_sugerencias_fecha_id", "sugerencias", ["fecha", "id"])


def downgrade() -> None:
    op.drop_index("ix_sugerencias_fecha_id", table_name="sugerencias")
    op.drop_table("sugerencias")
