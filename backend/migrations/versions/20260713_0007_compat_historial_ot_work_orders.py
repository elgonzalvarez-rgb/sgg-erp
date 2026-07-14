"""Compatibilizar historial_ot con el módulo Work Orders 5.2.

Revision ID: 20260713_0007
Revises: 20260713_0006
Create Date: 2026-07-13

Esta migración conserva las columnas históricas:
- campo
- valor_anterior
- valor_nuevo

Y agrega las columnas utilizadas por el módulo moderno:
- estado_anterior
- estado_nuevo
- comentario

No elimina datos ni renombra columnas existentes.
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260713_0007"
down_revision: str | None = "20260713_0006"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def _columns() -> set[str]:
    bind = op.get_bind()
    inspector = sa.inspect(bind)

    return {
        column["name"]
        for column in inspector.get_columns("historial_ot")
    }


def upgrade() -> None:
    existing = _columns()

    if "estado_anterior" not in existing:
        op.add_column(
            "historial_ot",
            sa.Column(
                "estado_anterior",
                sa.String(length=50),
                nullable=True,
            ),
        )

    if "estado_nuevo" not in existing:
        op.add_column(
            "historial_ot",
            sa.Column(
                "estado_nuevo",
                sa.String(length=50),
                nullable=True,
            ),
        )

    if "comentario" not in existing:
        op.add_column(
            "historial_ot",
            sa.Column(
                "comentario",
                sa.Text(),
                nullable=True,
            ),
        )

    # Refrescar la lista después de agregar columnas.
    existing = _columns()

    # Compatibilidad con el historial antiguo.
    if {
        "campo",
        "valor_anterior",
        "valor_nuevo",
        "estado_anterior",
        "estado_nuevo",
    }.issubset(existing):
        op.execute(
            """
            UPDATE historial_ot
            SET
                estado_anterior = COALESCE(
                    estado_anterior,
                    CASE
                        WHEN LOWER(COALESCE(campo, '')) = 'estado'
                        THEN valor_anterior
                        ELSE NULL
                    END
                ),
                estado_nuevo = COALESCE(
                    estado_nuevo,
                    CASE
                        WHEN LOWER(COALESCE(campo, '')) = 'estado'
                        THEN valor_nuevo
                        ELSE NULL
                    END
                )
            WHERE LOWER(COALESCE(campo, '')) = 'estado';
            """
        )

    if {
        "comentario",
        "campo",
        "valor_anterior",
        "valor_nuevo",
    }.issubset(existing):
        op.execute(
            """
            UPDATE historial_ot
            SET comentario = COALESCE(
                comentario,
                CASE
                    WHEN NULLIF(BTRIM(COALESCE(campo, '')), '') IS NULL
                    THEN NULL
                    ELSE CONCAT(
                        campo,
                        ': ',
                        COALESCE(valor_anterior, '—'),
                        ' → ',
                        COALESCE(valor_nuevo, '—')
                    )
                END
            )
            WHERE comentario IS NULL;
            """
        )


def downgrade() -> None:
    existing = _columns()

    if "comentario" in existing:
        op.drop_column("historial_ot", "comentario")

    if "estado_nuevo" in existing:
        op.drop_column("historial_ot", "estado_nuevo")

    if "estado_anterior" in existing:
        op.drop_column("historial_ot", "estado_anterior")
