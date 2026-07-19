from __future__ import annotations

from datetime import datetime
from decimal import Decimal
from typing import Any

from sqlalchemy import inspect, text
from sqlalchemy.orm import Session
from sqlalchemy import select

from app.core.client_policies import is_ecoser
from app.models.orden_trabajo import OrdenTrabajo


class CommercialExperienceService:
    """Capa tolerante a diferencias menores entre versiones de SGG.

    Consulta únicamente tablas existentes y devuelve respuestas seguras cuando
    una tabla o columna todavía no está disponible.
    """

    def __init__(self, db: Session):
        self.db = db
        self.inspector = inspect(db.get_bind())

    def _table_exists(self, table: str) -> bool:
        return table in self.inspector.get_table_names()

    def _columns(self, table: str) -> set[str]:
        if not self._table_exists(table):
            return set()
        return {column["name"] for column in self.inspector.get_columns(table)}

    def _scalar(self, sql: str, params: dict[str, Any] | None = None, default: Any = 0) -> Any:
        try:
            value = self.db.execute(text(sql), params or {}).scalar()
            return default if value is None else value
        except Exception:
            self.db.rollback()
            return default

    def _rows(self, sql: str, params: dict[str, Any] | None = None) -> list[dict[str, Any]]:
        try:
            return [dict(row._mapping) for row in self.db.execute(text(sql), params or {}).all()]
        except Exception:
            self.db.rollback()
            return []

    def summary(self) -> dict[str, Any]:
        total_clientes = self._scalar("SELECT COUNT(*) FROM clientes") if self._table_exists("clientes") else 0

        clientes_activos = total_clientes
        if "activo" in self._columns("clientes"):
            clientes_activos = self._scalar("SELECT COUNT(*) FROM clientes WHERE activo IS TRUE")

        quote_table = next((name for name in ("cotizaciones", "quotes", "presupuestos") if self._table_exists(name)), None)
        cotizaciones_abiertas = cotizaciones_aprobadas = 0
        monto_cotizado = Decimal("0")
        if quote_table:
            columns = self._columns(quote_table)
            status_col = next((c for c in ("estado", "status") if c in columns), None)
            total_col = next((c for c in ("total", "monto_total", "amount") if c in columns), None)
            if status_col:
                cotizaciones_abiertas = self._scalar(
                    f"SELECT COUNT(*) FROM {quote_table} WHERE UPPER(COALESCE({status_col}, '')) "
                    "NOT IN ('APROBADA','APPROVED','RECHAZADA','REJECTED','CANCELADA','CANCELLED')"
                )
                cotizaciones_aprobadas = self._scalar(
                    f"SELECT COUNT(*) FROM {quote_table} WHERE UPPER(COALESCE({status_col}, '')) "
                    "IN ('APROBADA','APPROVED')"
                )
            else:
                cotizaciones_abiertas = self._scalar(f"SELECT COUNT(*) FROM {quote_table}")
            if total_col:
                monto_cotizado = Decimal(str(self._scalar(f"SELECT COALESCE(SUM({total_col}),0) FROM {quote_table}", default=0)))

        ordenes_pendientes_entrega = 0
        if self._table_exists("ordenes_trabajo"):
            cols = self._columns("ordenes_trabajo")
            status_col = next((c for c in ("estado", "status") if c in cols), None)
            if status_col:
                ordenes_pendientes_entrega = self._scalar(
                    f"SELECT COUNT(*) FROM ordenes_trabajo WHERE UPPER(COALESCE({status_col},'')) "
                    "IN ('TERMINADA','FINALIZADA','READY','LISTA PARA ENTREGA')"
                )

        return {
            "total_clientes": int(total_clientes or 0),
            "clientes_activos": int(clientes_activos or 0),
            "cotizaciones_abiertas": int(cotizaciones_abiertas or 0),
            "cotizaciones_aprobadas": int(cotizaciones_aprobadas or 0),
            "monto_cotizado": monto_cotizado,
            "ordenes_pendientes_entrega": int(ordenes_pendientes_entrega or 0),
            "notificaciones_pendientes": 0,
        }

    def customer_snapshot(self, cliente_id: int) -> dict[str, Any] | None:
        if not self._table_exists("clientes"):
            return None

        client_cols = self._columns("clientes")
        select_cols = [c for c in ("id", "nombre", "razon_social", "rut", "correo", "email", "telefono") if c in client_cols]
        if "id" not in select_cols:
            return None

        customer = self._rows(
            f"SELECT {', '.join(select_cols)} FROM clientes WHERE id=:id LIMIT 1",
            {"id": cliente_id},
        )
        if not customer:
            return None
        c = customer[0]

        nombre = c.get("nombre") or c.get("razon_social") or f"Cliente {cliente_id}"
        correo = c.get("correo") or c.get("email")
        telefono = c.get("telefono")

        vehiculos: list[dict[str, Any]] = []
        if self._table_exists("vehiculos") and "cliente_id" in self._columns("vehiculos"):
            cols = self._columns("vehiculos")
            fields = [x for x in ("id", "patente", "placa", "marca", "modelo", "anio", "kilometraje") if x in cols]
            vehiculos = self._rows(
                f"SELECT {', '.join(fields)} FROM vehiculos WHERE cliente_id=:id ORDER BY id DESC LIMIT 100",
                {"id": cliente_id},
            )

        ordenes: list[dict[str, Any]] = []
        if self._table_exists("ordenes_trabajo"):
            cols = self._columns("ordenes_trabajo")
            client_fk = next((x for x in ("cliente_id", "client_id") if x in cols), None)
            if client_fk:
                fields = [x for x in ("id", "numero_ot", "numero", "codigo", "estado", "status", "total", "fecha_ingreso", "fecha", "created_at") if x in cols]
                ordenes = self._rows(
                    f"SELECT {', '.join(fields)} FROM ordenes_trabajo WHERE {client_fk}=:id ORDER BY id DESC LIMIT 100",
                    {"id": cliente_id},
                )

        cotizaciones: list[dict[str, Any]] = []
        quote_table = next((name for name in ("cotizaciones", "quotes", "presupuestos") if self._table_exists(name)), None)
        if quote_table:
            cols = self._columns(quote_table)
            client_fk = next((x for x in ("cliente_id", "client_id") if x in cols), None)
            if client_fk:
                fields = [x for x in ("id", "numero", "codigo", "estado", "status", "total", "fecha", "created_at") if x in cols]
                cotizaciones = self._rows(
                    f"SELECT {', '.join(fields)} FROM {quote_table} WHERE {client_fk}=:id ORDER BY id DESC LIMIT 100",
                    {"id": cliente_id},
                )
            elif "orden_id" in cols:
                fields = [f"q.{x}" for x in ("id", "numero", "codigo", "estado", "status", "total", "fecha", "created_at") if x in cols]
                cotizaciones = self._rows(
                    f"SELECT {', '.join(fields)} FROM {quote_table} q JOIN ordenes_trabajo ot ON ot.id=q.orden_id WHERE ot.cliente_id=:id ORDER BY q.id DESC LIMIT 100",
                    {"id": cliente_id},
                )

        timeline: list[dict[str, Any]] = []
        for item in vehiculos:
            timeline.append({
                "tipo": "VEHICULO",
                "titulo": f"Vehículo {item.get('patente') or item.get('placa') or item.get('id')}",
                "descripcion": "Vehículo asociado al cliente",
                "fecha": None,
                "estado": None,
                "referencia_id": item.get("id"),
                "metadata": item,
            })
        for item in ordenes:
            timeline.append({
                "tipo": "OT",
                "titulo": f"Orden de trabajo {item.get('numero_ot') or item.get('numero') or item.get('codigo') or item.get('id')}",
                "descripcion": "Actividad de taller",
                "fecha": item.get("created_at") or item.get("fecha_ingreso") or item.get("fecha"),
                "estado": item.get("estado") or item.get("status"),
                "referencia_id": item.get("id"),
                "metadata": item,
            })
        for item in cotizaciones:
            timeline.append({
                "tipo": "COTIZACION",
                "titulo": f"Cotización {item.get('numero') or item.get('codigo') or item.get('id')}",
                "descripcion": "Documento comercial",
                "fecha": item.get("created_at") or item.get("fecha"),
                "estado": item.get("estado") or item.get("status"),
                "referencia_id": item.get("id"),
                "metadata": item,
            })

        def date_key(item: dict[str, Any]) -> str:
            value = item.get("fecha")
            return str(value or "")

        timeline.sort(key=date_key, reverse=True)

        return {
            "cliente_id": cliente_id,
            "nombre": nombre,
            "rut": c.get("rut"),
            "correo": correo,
            "telefono": telefono,
            "vehiculos": vehiculos,
            "ordenes": ordenes,
            "cotizaciones": cotizaciones,
            "timeline": timeline,
        }

    def notification_preview(self, cliente_id: int, evento: str, referencia_id: int | None, tipo: str) -> dict[str, Any] | None:
        customer = self.customer_snapshot(cliente_id)
        if customer is None:
            return None

        event_messages = {
            "RECEPCION_CREADA": "Hemos registrado la recepción de su vehículo.",
            "COTIZACION_DISPONIBLE": "Su cotización ya se encuentra disponible para revisión.",
            "COTIZACION_APROBADA": "Su cotización fue aprobada y comenzaremos la coordinación del trabajo.",
            "TRABAJO_INICIADO": "El trabajo de su vehículo ha comenzado.",
            "TRABAJO_TERMINADO": "El trabajo ha finalizado y su vehículo está próximo a entrega.",
            "VEHICULO_LISTO": "Su vehículo se encuentra listo para retiro.",
        }
        body = event_messages.get(evento.upper(), f"Tenemos una actualización sobre su servicio: {evento}.")
        reference = f" Referencia: {referencia_id}." if referencia_id else ""
        message = f"Hola {customer['nombre']}, {body}{reference} SGG ERP · Confianza que mueve tu negocio"

        destination = customer.get("telefono") if tipo.upper() == "WHATSAPP" else customer.get("correo")
        return {
            "canal": tipo.upper(),
            "destinatario": destination,
            "mensaje": message,
            "listo_para_envio": bool(destination),
        }

    def profitability(self) -> dict[str, Any]:
        rows = []
        for order in self.db.scalars(select(OrdenTrabajo).order_by(OrdenTrabajo.fecha_ingreso.desc())).unique():
            if is_ecoser(order.cliente):
                continue
            revenue = round(float(order.total or 0), 2)
            parts_cost = round(sum(
                float(item.cantidad or 0) * float(getattr(item.repuesto_inventario, "costo", 0) or 0)
                for item in (order.repuestos or [])
            ), 2)
            labor_cost = round(float(order.costo_mano_obra_real or 0), 2)
            other_cost = round(float(order.otros_costos_reales or 0), 2)
            cost = round(parts_cost + labor_cost + other_cost, 2)
            margin = round(revenue - cost, 2)
            rows.append({
                "work_order_id": order.id,
                "numero_ot": order.numero_ot,
                "cliente": order.cliente.nombre,
                "estado": order.estado,
                "ingreso": revenue,
                "costo_repuestos": parts_cost,
                "costo_mano_obra": labor_cost,
                "otros_costos": other_cost,
                "costo_total": cost,
                "margen": margin,
                "margen_porcentaje": round((margin / revenue * 100) if revenue else 0, 1),
                "cierre_financiero": order.financiera_estado or "PENDIENTE",
            })
        revenue_total = round(sum(row["ingreso"] for row in rows), 2)
        cost_total = round(sum(row["costo_total"] for row in rows), 2)
        margin_total = round(revenue_total - cost_total, 2)
        return {
            "ingreso_total": revenue_total,
            "costo_total": cost_total,
            "margen_total": margin_total,
            "margen_porcentaje": round((margin_total / revenue_total * 100) if revenue_total else 0, 1),
            "ordenes_rentables": sum(row["margen"] >= 0 for row in rows),
            "ordenes_con_perdida": sum(row["margen"] < 0 for row in rows),
            "ordenes": rows,
        }

    def update_profitability_costs(self, work_order_id: int, labor: float, other: float, user_id: int) -> dict[str, Any]:
        order = self.db.get(OrdenTrabajo, work_order_id)
        if not order:
            raise ValueError("Orden de trabajo no encontrada")
        if is_ecoser(order.cliente):
            raise ValueError("Ecoser utiliza costos internos y no rentabilidad comercial")
        order.costo_mano_obra_real = round(float(labor), 2)
        order.otros_costos_reales = round(float(other), 2)
        from app.models.historial_ot import HistorialOT
        self.db.add(HistorialOT(
            orden_id=order.id, usuario_id=user_id, accion="COSTOS_REALES_ACTUALIZADOS",
            comentario=f"Mano de obra: {order.costo_mano_obra_real:.2f}; otros: {order.otros_costos_reales:.2f}.",
        ))
        self.db.commit()
        return next(row for row in self.profitability()["ordenes"] if row["work_order_id"] == order.id)
