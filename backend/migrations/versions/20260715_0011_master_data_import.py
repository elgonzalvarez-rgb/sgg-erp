"""master data and import fields

Revision ID: 20260715_0011
Revises: 20260715_0010
"""

from __future__ import annotations

from alembic import op
import sqlalchemy as sa
from sqlalchemy.engine.reflection import Inspector


revision = "20260715_0011"
down_revision = "20260715_0010"
branch_labels = None
depends_on = None


def _inspector() -> Inspector:
    return sa.inspect(op.get_bind())


def _column_names(table_name: str) -> set[str]:
    inspector = _inspector()
    if not inspector.has_table(table_name):
        return set()
    return {
        column["name"]
        for column in inspector.get_columns(table_name)
    }


def _constraint_names(table_name: str) -> set[str]:
    inspector = _inspector()
    if not inspector.has_table(table_name):
        return set()

    names: set[str] = set()

    for constraint in inspector.get_unique_constraints(table_name):
        name = constraint.get("name")
        if name:
            names.add(name)

    return names


def _add_column_if_missing(
    table_name: str,
    column: sa.Column,
) -> None:
    if column.name in _column_names(table_name):
        print(
            f"[SKIP] {table_name}.{column.name} ya existe."
        )
        return

    op.add_column(table_name, column)
    print(f"[OK] Columna creada: {table_name}.{column.name}")


def _drop_column_if_exists(
    table_name: str,
    column_name: str,
) -> None:
    if column_name not in _column_names(table_name):
        return

    op.drop_column(table_name, column_name)


def upgrade() -> None:
    _add_column_if_missing(
        "clientes",
        sa.Column("region", sa.String(100), nullable=True),
    )
    _add_column_if_missing(
        "clientes",
        sa.Column("condicion_pago", sa.String(100), nullable=True),
    )
    _add_column_if_missing(
        "clientes",
        sa.Column("observaciones", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        "clientes",
        sa.Column(
            "activo",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
    )

    _add_column_if_missing(
        "vehiculos",
        sa.Column("tipo_vehiculo", sa.String(80), nullable=True),
    )
    _add_column_if_missing(
        "vehiculos",
        sa.Column("combustible", sa.String(50), nullable=True),
    )
    _add_column_if_missing(
        "vehiculos",
        sa.Column("observaciones", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        "vehiculos",
        sa.Column(
            "activo",
            sa.Boolean(),
            nullable=False,
            server_default=sa.text("true"),
        ),
    )

    if "uq_vehiculos_vin" not in _constraint_names("vehiculos"):
        op.create_unique_constraint(
            "uq_vehiculos_vin",
            "vehiculos",
            ["vin"],
        )
        print("[OK] Restricción creada: uq_vehiculos_vin")
    else:
        print("[SKIP] uq_vehiculos_vin ya existe.")

    _add_column_if_missing(
        "repuestos",
        sa.Column("categoria", sa.String(100), nullable=True),
    )
    _add_column_if_missing(
        "repuestos",
        sa.Column("marca", sa.String(100), nullable=True),
    )
    _add_column_if_missing(
        "repuestos",
        sa.Column("proveedor", sa.String(200), nullable=True),
    )
    _add_column_if_missing(
        "repuestos",
        sa.Column(
            "costo",
            sa.Float(),
            nullable=False,
            server_default=sa.text("0"),
        ),
    )
    _add_column_if_missing(
        "repuestos",
        sa.Column("stock_maximo", sa.Float(), nullable=True),
    )
    _add_column_if_missing(
        "repuestos",
        sa.Column("compatibilidad", sa.Text(), nullable=True),
    )
    _add_column_if_missing(
        "repuestos",
        sa.Column("lote_serie", sa.String(120), nullable=True),
    )


def downgrade() -> None:
    _drop_column_if_exists("repuestos", "lote_serie")
    _drop_column_if_exists("repuestos", "compatibilidad")
    _drop_column_if_exists("repuestos", "stock_maximo")
    _drop_column_if_exists("repuestos", "costo")
    _drop_column_if_exists("repuestos", "proveedor")
    _drop_column_if_exists("repuestos", "marca")
    _drop_column_if_exists("repuestos", "categoria")

    if "uq_vehiculos_vin" in _constraint_names("vehiculos"):
        op.drop_constraint(
            "uq_vehiculos_vin",
            "vehiculos",
            type_="unique",
        )

    _drop_column_if_exists("vehiculos", "activo")
    _drop_column_if_exists("vehiculos", "observaciones")
    _drop_column_if_exists("vehiculos", "combustible")
    _drop_column_if_exists("vehiculos", "tipo_vehiculo")

    _drop_column_if_exists("clientes", "activo")
    _drop_column_if_exists("clientes", "observaciones")
    _drop_column_if_exists("clientes", "condicion_pago")
    _drop_column_if_exists("clientes", "region")
