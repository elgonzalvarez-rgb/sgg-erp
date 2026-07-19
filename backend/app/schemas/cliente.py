from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class ClienteBase(BaseModel):
    rut: str = Field(
        min_length=7,
        max_length=20,
    )
    nombre: str = Field(
        min_length=2,
        max_length=200,
    )
    giro: str | None = Field(
        default=None,
        max_length=150,
    )
    contacto: str | None = Field(
        default=None,
        max_length=150,
    )
    telefono: str | None = Field(
        default=None,
        max_length=30,
    )
    email: EmailStr | None = None
    direccion: str | None = Field(
        default=None,
        max_length=250,
    )
    comuna: str | None = Field(
        default=None,
        max_length=100,
    )
    ciudad: str | None = Field(
        default=None,
        max_length=100,
    )
    region: str | None = Field(
        default=None,
        max_length=100,
    )
    condicion_pago: str | None = Field(
        default=None,
        max_length=100,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )
    activo: bool = True

    @field_validator("rut", "nombre")
    @classmethod
    def clean_required(
        cls,
        value: str | None,
    ) -> str | None:
        # ClienteRead puede recibir datos históricos incompletos.
        # ClienteCreate mantiene rut y nombre como obligatorios.
        if value is None:
            return None

        return value.strip()


class ClienteCreate(ClienteBase):
    pass


class ClienteUpdate(BaseModel):
    rut: str | None = Field(
        default=None,
        max_length=20,
    )
    nombre: str | None = Field(
        default=None,
        max_length=200,
    )
    giro: str | None = None
    contacto: str | None = None
    telefono: str | None = None
    email: EmailStr | None = None
    direccion: str | None = None
    comuna: str | None = None
    ciudad: str | None = None
    region: str | None = None
    condicion_pago: str | None = None
    observaciones: str | None = None
    activo: bool | None = None

    @field_validator(
        "rut",
        "nombre",
        "giro",
        "contacto",
        "telefono",
        "direccion",
        "comuna",
        "ciudad",
        "region",
        "condicion_pago",
        "observaciones",
    )
    @classmethod
    def clean_optional(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        cleaned = value.strip()
        return cleaned or None


class ClienteRead(ClienteBase):
    id: int

    # Compatibilidad de lectura con registros históricos que fueron
    # creados antes de que RUT fuera obligatorio en el ERP.
    rut: str | None = Field(
        default=None,
        max_length=20,
    )

    model_config = ConfigDict(
        from_attributes=True,
    )


ClienteResponse = ClienteRead
