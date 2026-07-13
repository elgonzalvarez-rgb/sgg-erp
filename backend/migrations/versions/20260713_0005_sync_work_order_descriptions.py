"""Compatibilidad entre descripcion y descripcion_falla de órdenes.

Revision ID: 20260713_0005
Revises: 20260713_0004
Create Date: 2026-07-13
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op


revision: str = "20260713_0005"
down_revision: str | None = "20260713_0004"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """
    Mantiene compatibilidad entre la estructura antigua y la nueva.

    - El sistema antiguo utiliza descripcion_falla.
    - El sistema nuevo utiliza descripcion.
    - El trigger completa ambos valores automáticamente.
    """

    # Completa registros antiguos que pudieran contener valores nulos.
    op.execute(
        """
        UPDATE ordenes_trabajo
        SET descripcion_falla = COALESCE(
            NULLIF(descripcion_falla, ''),
            NULLIF(descripcion, ''),
            'Sin descripción'
        )
        WHERE descripcion_falla IS NULL
           OR BTRIM(descripcion_falla) = '';
        """
    )

    # Valor de respaldo para inserciones que no informen la columna antigua.
    op.alter_column(
        "ordenes_trabajo",
        "descripcion_falla",
        existing_type=sa.String(),
        nullable=False,
        server_default=sa.text("'Sin descripción'"),
    )

    # Función que sincroniza la columna moderna y la heredada.
    op.execute(
        """
        CREATE OR REPLACE FUNCTION sgg_sync_ot_descriptions()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        BEGIN
            NEW.descripcion := COALESCE(
                NULLIF(BTRIM(NEW.descripcion), ''),
                NULLIF(BTRIM(NEW.descripcion_falla), ''),
                'Sin descripción'
            );

            NEW.descripcion_falla := COALESCE(
                NULLIF(BTRIM(NEW.descripcion_falla), ''),
                NULLIF(BTRIM(NEW.descripcion), ''),
                'Sin descripción'
            );

            RETURN NEW;
        END;
        $$;
        """
    )

    op.execute(
        """
        DROP TRIGGER IF EXISTS trg_sgg_sync_ot_descriptions
        ON ordenes_trabajo;
        """
    )

    op.execute(
        """
        CREATE TRIGGER trg_sgg_sync_ot_descriptions
        BEFORE INSERT OR UPDATE
        ON ordenes_trabajo
        FOR EACH ROW
        EXECUTE FUNCTION sgg_sync_ot_descriptions();
        """
    )


def downgrade() -> None:
    """Elimina la capa de compatibilidad."""

    op.execute(
        """
        DROP TRIGGER IF EXISTS trg_sgg_sync_ot_descriptions
        ON ordenes_trabajo;
        """
    )

    op.execute(
        """
        DROP FUNCTION IF EXISTS sgg_sync_ot_descriptions();
        """
    )

    op.alter_column(
        "ordenes_trabajo",
        "descripcion_falla",
        existing_type=sa.String(),
        nullable=False,
        server_default=None,
    )