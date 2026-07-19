from datetime import datetime
from typing import Optional
from pydantic import BaseModel, ConfigDict, field_validator


# =====================================================
# BASE
# =====================================================

class OrdenTrabajoBase(BaseModel):
    vehiculo_id: int
    descripcion: str
    estado: str = "ABIERTA"


# =====================================================
# CREATE
# =====================================================

class OrdenTrabajoCreate(OrdenTrabajoBase):
    pass


# =====================================================
# UPDATE
# =====================================================

class OrdenTrabajoUpdate(BaseModel):
    descripcion: Optional[str] = None
    estado: Optional[str] = None


# =====================================================
# CIERRE TÉCNICO
# =====================================================

class CierreTecnicoRequest(BaseModel):
    """Solicitud de cierre técnico de OT"""
    cierre_resultado: str
    cierre_trabajo_realizado: str
    cierre_recomendaciones: str
    cierre_pendientes: str
    cierre_recibido_por: str
    
    @field_validator('cierre_resultado')
    @classmethod
    def validar_resultado(cls, v):
        valores_validos = ['Operativo', 'En Reparación', 'Pendiente', 'Devuelto']
        if v not in valores_validos:
            raise ValueError(f'cierre_resultado debe ser uno de: {valores_validos}')
        return v
    
    @field_validator('cierre_trabajo_realizado', 'cierre_recomendaciones', 'cierre_pendientes', 'cierre_recibido_por')
    @classmethod
    def validar_no_vacio(cls, v):
        if not v or len(v.strip()) < 3:
            raise ValueError('Campo requerido: mínimo 3 caracteres')
        # Detectar texto basura (caracteres repetidos sin sentido)
        if all(c == v[0] for c in v):
            raise ValueError('Campo inválido: texto no válido')
        return v.strip()
    
    model_config = ConfigDict(from_attributes=True)


class CierreTecnicoResponse(BaseModel):
    """Respuesta de cierre técnico"""
    id: int
    numero_ot: str
    cierre_estado: str
    cierre_trabajo_realizado: str
    cierre_resultado: str
    cierre_enviado_en: Optional[datetime] = None
    
    model_config = ConfigDict(from_attributes=True)


# =====================================================
# READ
# =====================================================

class OrdenTrabajoRead(OrdenTrabajoBase):
    id: int
    numero_ot: Optional[str] = None
    fecha_creacion: Optional[datetime] = None
    cierre_estado: Optional[str] = None
    cierre_resultado: Optional[str] = None
    cierre_trabajo_realizado: Optional[str] = None
    cierre_recomendaciones: Optional[str] = None
    cierre_pendientes: Optional[str] = None

    model_config = ConfigDict(
        from_attributes=True
    )


# Compatibilidad
OrdenTrabajoResponse = OrdenTrabajoRead
