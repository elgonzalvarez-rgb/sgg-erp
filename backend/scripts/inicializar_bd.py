"""Compatibilidad: la base de datos ahora se administra exclusivamente con Alembic."""


def main() -> None:
    print("SGG ERP usa migraciones Alembic para administrar la base de datos.")
    print("Ejecuta: alembic upgrade head")


if __name__ == "__main__":
    main()
