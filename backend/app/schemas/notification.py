from datetime import datetime

from pydantic import BaseModel
from pydantic import ConfigDict


# =====================================================
# BASE
# =====================================================

class NotificationBase(BaseModel):

    titulo: str

    mensaje: str

    tipo: str = "INFO"


# =====================================================
# CREATE
# =====================================================

class NotificationCreate(NotificationBase):

    usuario_id: int


# =====================================================
# READ
# =====================================================

class NotificationRead(NotificationBase):

    id: int

    usuario_id: int

    leida: bool

    fecha: datetime

    model_config = ConfigDict(

        from_attributes=True,

    )