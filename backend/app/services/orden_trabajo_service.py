from datetime import datetime
from sqlalchemy.orm import Session
from fastapi import HTTPException

from app.crud.orden_trabajo import OrdenTrabajoCRUD
from app.services.base_service import BaseService
from app.schemas.orden_trabajo import CierreTecnicoRequest


class OrdenTrabajoService(BaseService):

    def __init__(self, db: Session):

        super().__init__(OrdenTrabajoCRUD(db))

        self.db = db

    # --------------------------
    # Consultas
    # --------------------------

    def obtener_por_cliente(self, cliente_id: int):

        return self.crud.obtener_por_cliente(cliente_id)

    def obtener_por_vehiculo(self, vehiculo_id: int):

        return self.crud.obtener_por_vehiculo(vehiculo_id)

    def obtener_por_estado(self, estado: str):

        return self.crud.obtener_por_estado(estado)

    def obtener_abiertas(self):

        return self.crud.obtener_abiertas()

    # --------------------------
    # Validaciones de Cierre
    # --------------------------

    def _validar_checklist_completado(self, orden) -> bool:
        """Verifica que todos los checkpoints estén completados"""
        campos_requeridos = [
            'cierre_checklist',
            'cierre_resultado',
            'cierre_trabajo_realizado',
            'cierre_recomendaciones',
            'cierre_pendientes',
            'cierre_recibido_por'
        ]
        
        for campo in campos_requeridos:
            valor = getattr(orden, campo, None)
            if not valor or (isinstance(valor, str) and len(valor.strip()) == 0):
                return False
        return True

    def _validar_no_texto_basura(self, texto: str, campo_nombre: str) -> None:
        """Detecta y rechaza texto basura"""
        if not texto or len(texto.strip()) < 3:
            raise ValueError(f"{campo_nombre}: texto muy corto o vacío")
        
        # Detectar caracteres repetidos sin sentido
        if all(c == texto[0] for c in texto if c != ' '):
            raise ValueError(f"{campo_nombre}: texto no válido (caracteres repetidos)")
        
        # Detectar patrones de spam (ej: "asdsad", "sadsa")
        patrones_spam = ['asd', 'qwe', 'zxc', 'dfg', 'hjk']
        texto_lower = texto.lower()
        for patron in patrones_spam:
            if texto_lower.count(patron) > 1:
                raise ValueError(f"{campo_nombre}: contiene texto inválido")

    def _validar_resultado_valido(self, resultado: str) -> None:
        """Valida que el resultado sea uno de los valores permitidos"""
        valores_permitidos = ['Operativo', 'En Reparación', 'Pendiente', 'Devuelto']
        if resultado not in valores_permitidos:
            raise ValueError(
                f"cierre_resultado debe ser uno de: {', '.join(valores_permitidos)}. "
                f"Recibido: {resultado}"
            )

    # --------------------------
    # Cerrar OT
    # --------------------------

    def cerrar_ot(self, orden_id: int, datos_cierre: CierreTecnicoRequest = None):
        """
        Cierra una orden de trabajo con validaciones.
        
        Args:
            orden_id: ID de la orden
            datos_cierre: Datos del cierre técnico
            
        Raises:
            ValueError: Si validaciones fallan
            HTTPException: Si la orden no existe
        """
        orden = self.crud.obtener(orden_id)

        if orden is None:
            raise HTTPException(
                status_code=404,
                detail="Orden de trabajo no encontrada."
            )

        # Si se proporcionan datos de cierre, aplicarlos y validar
        if datos_cierre:
            try:
                # Validar campos obligatorios
                self._validar_no_texto_basura(
                    datos_cierre.cierre_trabajo_realizado,
                    "Trabajo realizado"
                )
                self._validar_no_texto_basura(
                    datos_cierre.cierre_recomendaciones,
                    "Recomendaciones"
                )
                self._validar_no_texto_basura(
                    datos_cierre.cierre_pendientes,
                    "Pendientes"
                )
                self._validar_no_texto_basura(
                    datos_cierre.cierre_recibido_por,
                    "Recibido por"
                )
                self._validar_resultado_valido(datos_cierre.cierre_resultado)

                # Aplicar datos validados
                orden.cierre_trabajo_realizado = datos_cierre.cierre_trabajo_realizado
                orden.cierre_recomendaciones = datos_cierre.cierre_recomendaciones
                orden.cierre_pendientes = datos_cierre.cierre_pendientes
                orden.cierre_recibido_por = datos_cierre.cierre_recibido_por
                orden.cierre_resultado = datos_cierre.cierre_resultado
                orden.cierre_estado = "ENVIADO"
                orden.cierre_enviado_en = datetime.utcnow()

            except ValueError as e:
                raise HTTPException(
                    status_code=422,
                    detail=f"Error de validación: {str(e)}"
                )

        # Verificar que el checklist esté completo antes de cerrar
        if not self._validar_checklist_completado(orden):
            raise HTTPException(
                status_code=400,
                detail="No se puede cerrar la OT: faltan campos requeridos en el checklist."
            )

        # Actualizar estado
        orden.estado = "CERRADA"
        self.db.commit()
        self.db.refresh(orden)

        return orden
