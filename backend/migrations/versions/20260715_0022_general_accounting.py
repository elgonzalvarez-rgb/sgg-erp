"""general accounting

Revision ID: 20260715_0022
Revises: 20260715_0021
"""

from alembic import op
import sqlalchemy as sa


revision = "20260715_0022"
down_revision = "20260715_0021"
branch_labels = None
depends_on = None


def _table_exists(name: str) -> bool:
    return sa.inspect(
        op.get_bind()
    ).has_table(name)


def upgrade() -> None:
    if not _table_exists("cuentas_contables"):
        op.create_table(
            "cuentas_contables",
            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
            ),
            sa.Column(
                "codigo",
                sa.String(30),
                nullable=False,
            ),
            sa.Column(
                "nombre",
                sa.String(180),
                nullable=False,
            ),
            sa.Column(
                "tipo",
                sa.String(30),
                nullable=False,
            ),
            sa.Column(
                "naturaleza",
                sa.String(20),
                nullable=False,
            ),
            sa.Column(
                "cuenta_padre_id",
                sa.Integer(),
                sa.ForeignKey(
                    "cuentas_contables.id"
                ),
                nullable=True,
            ),
            sa.Column(
                "permite_movimientos",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
            sa.Column(
                "activa",
                sa.Boolean(),
                nullable=False,
                server_default=sa.true(),
            ),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.Column(
                "updated_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.UniqueConstraint(
                "codigo",
                name="uq_cuentas_contables_codigo",
            ),
        )

        op.create_index(
            "ix_cuentas_contables_tipo",
            "cuentas_contables",
            ["tipo"],
        )

    if not _table_exists("asientos_contables"):
        op.create_table(
            "asientos_contables",
            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
            ),
            sa.Column(
                "numero",
                sa.String(30),
                nullable=False,
            ),
            sa.Column(
                "fecha",
                sa.DateTime(),
                nullable=False,
            ),
            sa.Column(
                "glosa",
                sa.String(500),
                nullable=False,
            ),
            sa.Column(
                "referencia",
                sa.String(180),
                nullable=True,
            ),
            sa.Column(
                "origen",
                sa.String(50),
                nullable=False,
                server_default="MANUAL",
            ),
            sa.Column(
                "estado",
                sa.String(20),
                nullable=False,
                server_default="BORRADOR",
            ),
            sa.Column(
                "creado_por_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id"),
                nullable=False,
            ),
            sa.Column(
                "contabilizado_por_id",
                sa.Integer(),
                sa.ForeignKey("usuarios.id"),
                nullable=True,
            ),
            sa.Column(
                "contabilizado_en",
                sa.DateTime(),
                nullable=True,
            ),
            sa.Column(
                "created_at",
                sa.DateTime(),
                nullable=False,
                server_default=sa.func.now(),
            ),
            sa.UniqueConstraint(
                "numero",
                name="uq_asientos_contables_numero",
            ),
        )

        op.create_index(
            "ix_asientos_contables_fecha",
            "asientos_contables",
            ["fecha"],
        )
        op.create_index(
            "ix_asientos_contables_estado",
            "asientos_contables",
            ["estado"],
        )

    if not _table_exists(
        "lineas_asiento_contable"
    ):
        op.create_table(
            "lineas_asiento_contable",
            sa.Column(
                "id",
                sa.Integer(),
                primary_key=True,
            ),
            sa.Column(
                "asiento_id",
                sa.Integer(),
                sa.ForeignKey(
                    "asientos_contables.id",
                    ondelete="CASCADE",
                ),
                nullable=False,
            ),
            sa.Column(
                "cuenta_id",
                sa.Integer(),
                sa.ForeignKey(
                    "cuentas_contables.id"
                ),
                nullable=False,
            ),
            sa.Column(
                "descripcion",
                sa.String(500),
                nullable=True,
            ),
            sa.Column(
                "debe",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "haber",
                sa.Float(),
                nullable=False,
                server_default="0",
            ),
            sa.Column(
                "centro_costo",
                sa.String(150),
                nullable=True,
            ),
        )

        op.create_index(
            "ix_lineas_asiento_asiento",
            "lineas_asiento_contable",
            ["asiento_id"],
        )
        op.create_index(
            "ix_lineas_asiento_cuenta",
            "lineas_asiento_contable",
            ["cuenta_id"],
        )

    connection = op.get_bind()

    accounts = [
        (
            "1.1.01",
            "Caja",
            "ACTIVO",
            "DEUDORA",
        ),
        (
            "1.1.02",
            "Bancos",
            "ACTIVO",
            "DEUDORA",
        ),
        (
            "1.1.03",
            "Clientes",
            "ACTIVO",
            "DEUDORA",
        ),
        (
            "1.1.04",
            "Inventario de repuestos",
            "ACTIVO",
            "DEUDORA",
        ),
        (
            "2.1.01",
            "Proveedores",
            "PASIVO",
            "ACREEDORA",
        ),
        (
            "2.1.02",
            "IVA débito y crédito",
            "PASIVO",
            "ACREEDORA",
        ),
        (
            "3.1.01",
            "Capital",
            "PATRIMONIO",
            "ACREEDORA",
        ),
        (
            "4.1.01",
            "Ingresos por servicios",
            "INGRESO",
            "ACREEDORA",
        ),
        (
            "5.1.01",
            "Costo de repuestos",
            "GASTO",
            "DEUDORA",
        ),
        (
            "5.1.02",
            "Gastos operacionales",
            "GASTO",
            "DEUDORA",
        ),
    ]

    account_table = sa.table(
        "cuentas_contables",
        sa.column("codigo", sa.String),
        sa.column("nombre", sa.String),
        sa.column("tipo", sa.String),
        sa.column("naturaleza", sa.String),
        sa.column(
            "permite_movimientos",
            sa.Boolean,
        ),
        sa.column("activa", sa.Boolean),
    )

    for code, name, type_value, nature in accounts:
        exists = connection.execute(
            sa.text(
                "SELECT 1 FROM cuentas_contables "
                "WHERE codigo = :codigo"
            ),
            {"codigo": code},
        ).first()

        if exists is None:
            op.bulk_insert(
                account_table,
                [
                    {
                        "codigo": code,
                        "nombre": name,
                        "tipo": type_value,
                        "naturaleza": nature,
                        "permite_movimientos": True,
                        "activa": True,
                    }
                ],
            )


def downgrade() -> None:
    if _table_exists(
        "lineas_asiento_contable"
    ):
        op.drop_table(
            "lineas_asiento_contable"
        )

    if _table_exists(
        "asientos_contables"
    ):
        op.drop_table(
            "asientos_contables"
        )

    if _table_exists(
        "cuentas_contables"
    ):
        op.drop_table(
            "cuentas_contables"
        )
