"""Corregir sincronización de descripciones de órdenes de trabajo.

Revision ID: 20260713_0006
Revises: 20260713_0005
Create Date: 2026-07-13
"""

from collections.abc import Sequence

from alembic import op


revision: str = "20260713_0006"
down_revision: str | None = "20260713_0005"
branch_labels: Sequence[str] | None = None
depends_on: Sequence[str] | None = None


def upgrade() -> None:
    """Sincroniza descripcion y descripcion_falla correctamente."""

    # Corrige registros existentes donde quedó el texto predeterminado.
    op.execute(
        """
        UPDATE ordenes_trabajo
        SET descripcion_falla = descripcion
        WHERE descripcion IS NOT NULL
          AND BTRIM(descripcion) <> ''
          AND (
              descripcion_falla IS NULL
              OR BTRIM(descripcion_falla) = ''
              OR descripcion_falla = 'Sin descripción'
          );
        """
    )

    # Sustituye la función por una versión que trata
    # "Sin descripción" como un valor vacío o provisional.
    op.execute(
        """
        CREATE OR REPLACE FUNCTION sgg_sync_ot_descriptions()
        RETURNS TRIGGER
        LANGUAGE plpgsql
        AS $$
        DECLARE
            descripcion_nueva TEXT;
            descripcion_falla_nueva TEXT;
        BEGIN
            descripcion_nueva := NULLIF(BTRIM(NEW.descripcion), '');

            descripcion_falla_nueva := NULLIF(
                BTRIM(NEW.descripcion_falla),
                ''
            );

            IF descripcion_falla_nueva = 'Sin descripción' THEN
                descripcion_falla_nueva := NULL;
            END IF;

            NEW.descripcion := COALESCE(
                descripcion_nueva,
                descripcion_falla_nueva,
                'Sin descripción'
            );

            NEW.descripcion_falla := COALESCE(
                descripcion_falla_nueva,
                descripcion_nueva,
                'Sin descripción'
            );

            RETURN NEW;
        END;
        $$;
        """
    )


def downgrade() -> None:
    """Restaura la función anterior."""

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