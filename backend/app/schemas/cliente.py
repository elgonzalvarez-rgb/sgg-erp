from pydantic import (
    BaseModel,
    ConfigDict,
    EmailStr,
    Field,
    field_validator,
)


class ClienteBase(BaseModel):
    nombre: str = Field(min_length=2, max_length=200)
    giro: str | None = Field(default=None, max_length=150)
    contacto: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None
    direccion: str | None = Field(default=None, max_length=250)
    comuna: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)
    region: str | None = Field(default=None, max_length=100)
    condicion_pago: str | None = Field(
        default=None,
        max_length=100,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )
    activo: bool = True

    @field_validator("nombre")
    @classmethod
    def limpiar_nombre(cls, value: str) -> str:
        value = value.strip()

        if not value:
            raise ValueError("El nombre del cliente es obligatorio.")

        return value


class ClienteCreate(ClienteBase):
    # El RUT sigue siendo obligatorio para todos los clientes nuevos.
    rut: str = Field(min_length=7, max_length=20)

    @field_validator("rut")
    @classmethod
    def limpiar_rut(cls, value: str) -> str:
        value = value.strip().upper()

        if not value:
            raise ValueError("El RUT del cliente es obligatorio.")

        return value


class ClienteUpdate(BaseModel):
    rut: str | None = Field(
        default=None,
        min_length=7,
        max_length=20,
    )
    nombre: str | None = Field(
        default=None,
        min_length=2,
        max_length=200,
    )
    giro: str | None = Field(default=None, max_length=150)
    contacto: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=30)
    email: EmailStr | None = None
    direccion: str | None = Field(default=None, max_length=250)
    comuna: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)
    region: str | None = Field(default=None, max_length=100)
    condicion_pago: str | None = Field(
        default=None,
        max_length=100,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )
    activo: bool | None = None

    @field_validator("rut", "nombre")
    @classmethod
    def limpiar_textos_requeridos(
        cls,
        value: str | None,
    ) -> str | None:
        if value is None:
            return None

        value = value.strip()

        if not value:
            raise ValueError(
                "El campo no puede contener solamente espacios."
            )

        return value


class ClienteRead(ClienteBase):
    id: int

    # Compatibilidad temporal con registros históricos.
    # Los clientes nuevos continúan exigiendo RUT mediante ClienteCreate.
    rut: str | None = None

    model_config = ConfigDict(from_attributes=True)


ClienteResponse = ClienteRead