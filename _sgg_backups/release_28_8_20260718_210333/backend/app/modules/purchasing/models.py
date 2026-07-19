from datetime import datetime

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    String,
    Text,
    UniqueConstraint,
)
from sqlalchemy.orm import relationship

from app.database.database import Base


class Supplier(Base):
    __tablename__ = "proveedores"

    id = Column(Integer, primary_key=True, index=True)
    rut = Column(String(20), nullable=False, unique=True, index=True)
    razon_social = Column(String(200), nullable=False, index=True)
    nombre_fantasia = Column(String(200), nullable=True)
    giro = Column(String(200), nullable=True)
    contacto = Column(String(150), nullable=True)
    telefono = Column(String(40), nullable=True)
    email = Column(String(200), nullable=True)
    sitio_web = Column(String(250), nullable=True)
    direccion = Column(String(300), nullable=True)
    comuna = Column(String(100), nullable=True)
    ciudad = Column(String(100), nullable=True)
    region = Column(String(100), nullable=True)
    banco = Column(String(120), nullable=True)
    tipo_cuenta = Column(String(80), nullable=True)
    numero_cuenta = Column(String(100), nullable=True)
    condicion_pago = Column(String(120), nullable=True)
    dias_credito = Column(Integer, nullable=False, default=0)
    plazo_entrega_dias = Column(Integer, nullable=False, default=0)
    observaciones = Column(Text, nullable=True)
    activo = Column(Boolean, nullable=False, default=True)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    catalogo = relationship(
        "SupplierPart",
        back_populates="proveedor",
        cascade="all, delete-orphan",
    )


class SupplierPart(Base):
    __tablename__ = "proveedor_repuestos"
    __table_args__ = (
        UniqueConstraint(
            "proveedor_id",
            "repuesto_id",
            name="uq_proveedor_repuesto",
        ),
    )

    id = Column(Integer, primary_key=True, index=True)
    proveedor_id = Column(
        Integer,
        ForeignKey("proveedores.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    repuesto_id = Column(
        Integer,
        ForeignKey("repuestos.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    codigo_proveedor = Column(String(100), nullable=True)
    precio_ultimo = Column(Float, nullable=False, default=0)
    plazo_entrega_dias = Column(Integer, nullable=False, default=0)
    compra_minima = Column(Float, nullable=False, default=1)
    es_preferido = Column(Boolean, nullable=False, default=False)
    observaciones = Column(Text, nullable=True)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    proveedor = relationship("Supplier", back_populates="catalogo")
    repuesto = relationship("Repuesto")


class PurchaseOrder(Base):
    __tablename__ = "ordenes_compra"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(30), nullable=False, unique=True, index=True)
    proveedor_id = Column(
        Integer,
        ForeignKey("proveedores.id"),
        nullable=False,
        index=True,
    )
    estado = Column(String(30), nullable=False, default="BORRADOR", index=True)
    fecha_emision = Column(DateTime, nullable=False, default=datetime.utcnow)
    fecha_entrega_estimada = Column(DateTime, nullable=True)
    moneda = Column(String(10), nullable=False, default="CLP")
    observaciones = Column(Text, nullable=True)
    subtotal = Column(Float, nullable=False, default=0)
    descuento = Column(Float, nullable=False, default=0)
    iva = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)
    created_by_id = Column(Integer, ForeignKey("usuarios.id"), nullable=False)
    created_at = Column(DateTime, nullable=False, default=datetime.utcnow)
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    proveedor = relationship("Supplier")
    created_by = relationship("Usuario")
    items = relationship(
        "PurchaseOrderItem",
        back_populates="orden",
        cascade="all, delete-orphan",
        order_by="PurchaseOrderItem.id",
    )
    recepciones = relationship(
        "PurchaseReceipt",
        back_populates="orden",
        cascade="all, delete-orphan",
        order_by="PurchaseReceipt.fecha_recepcion.desc()",
    )


class PurchaseOrderItem(Base):
    __tablename__ = "orden_compra_items"

    id = Column(Integer, primary_key=True, index=True)
    orden_compra_id = Column(
        Integer,
        ForeignKey("ordenes_compra.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    repuesto_id = Column(
        Integer,
        ForeignKey("repuestos.id"),
        nullable=False,
        index=True,
    )
    descripcion = Column(String(300), nullable=False)
    cantidad = Column(Float, nullable=False, default=1)
    precio_unitario = Column(Float, nullable=False, default=0)
    descuento = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)
    cantidad_recibida = Column(Float, nullable=False, default=0)

    orden = relationship("PurchaseOrder", back_populates="items")
    repuesto = relationship("Repuesto")


class PurchaseReceipt(Base):
    __tablename__ = "recepciones_compra"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(30), nullable=False, unique=True, index=True)
    orden_compra_id = Column(
        Integer,
        ForeignKey("ordenes_compra.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    fecha_recepcion = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
    )
    documento_referencia = Column(String(120), nullable=True)
    observaciones = Column(Text, nullable=True)
    recibido_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    orden = relationship(
        "PurchaseOrder",
        back_populates="recepciones",
    )
    recibido_por = relationship("Usuario")
    items = relationship(
        "PurchaseReceiptItem",
        back_populates="recepcion",
        cascade="all, delete-orphan",
        order_by="PurchaseReceiptItem.id",
    )


class PurchaseReceiptItem(Base):
    __tablename__ = "recepcion_compra_items"

    id = Column(Integer, primary_key=True, index=True)
    recepcion_id = Column(
        Integer,
        ForeignKey("recepciones_compra.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    orden_item_id = Column(
        Integer,
        ForeignKey("orden_compra_items.id"),
        nullable=False,
        index=True,
    )
    repuesto_id = Column(
        Integer,
        ForeignKey("repuestos.id"),
        nullable=False,
        index=True,
    )
    cantidad = Column(Float, nullable=False)
    costo_unitario = Column(Float, nullable=False, default=0)
    stock_anterior = Column(Float, nullable=False, default=0)
    stock_nuevo = Column(Float, nullable=False, default=0)

    recepcion = relationship(
        "PurchaseReceipt",
        back_populates="items",
    )
    orden_item = relationship("PurchaseOrderItem")
    repuesto = relationship("Repuesto")


class PurchaseOrderEmail(Base):
    __tablename__ = "orden_compra_envios"

    id = Column(Integer, primary_key=True, index=True)
    orden_compra_id = Column(
        Integer,
        ForeignKey("ordenes_compra.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    destinatario = Column(String(250), nullable=False)
    copia = Column(String(1000), nullable=True)
    asunto = Column(String(300), nullable=False)
    mensaje = Column(Text, nullable=True)
    estado = Column(String(30), nullable=False, default="ENVIADO")
    error = Column(Text, nullable=True)
    enviado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    enviado_en = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
    )

    orden = relationship("PurchaseOrder")
    enviado_por = relationship("Usuario")


class PurchaseRequisition(Base):
    __tablename__ = "solicitudes_compra"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(String(30), nullable=False, unique=True, index=True)
    estado = Column(
        String(30),
        nullable=False,
        default="BORRADOR",
        index=True,
    )
    prioridad = Column(
        String(20),
        nullable=False,
        default="NORMAL",
        index=True,
    )
    centro_costo = Column(String(150), nullable=True)
    motivo = Column(String(500), nullable=False)
    observaciones = Column(Text, nullable=True)
    solicitado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
        index=True,
    )
    aprobado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    rechazado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    convertido_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    orden_compra_id = Column(
        Integer,
        ForeignKey("ordenes_compra.id"),
        nullable=True,
        unique=True,
    )
    work_order_id = Column(Integer, ForeignKey("ordenes_trabajo.id", ondelete="SET NULL"), nullable=True, index=True)
    inventory_reservation_id = Column(Integer, ForeignKey("inventory_reservations.id", ondelete="SET NULL"), nullable=True, index=True)
    motivo_rechazo = Column(Text, nullable=True)
    solicitada_en = Column(DateTime, nullable=True)
    aprobada_en = Column(DateTime, nullable=True)
    rechazada_en = Column(DateTime, nullable=True)
    convertida_en = Column(DateTime, nullable=True)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    solicitado_por = relationship(
        "Usuario",
        foreign_keys=[solicitado_por_id],
    )
    aprobado_por = relationship(
        "Usuario",
        foreign_keys=[aprobado_por_id],
    )
    rechazado_por = relationship(
        "Usuario",
        foreign_keys=[rechazado_por_id],
    )
    convertido_por = relationship(
        "Usuario",
        foreign_keys=[convertido_por_id],
    )
    orden_compra = relationship("PurchaseOrder")
    work_order = relationship("OrdenTrabajo")
    items = relationship(
        "PurchaseRequisitionItem",
        back_populates="solicitud",
        cascade="all, delete-orphan",
        order_by="PurchaseRequisitionItem.id",
    )


class PurchaseRequisitionItem(Base):
    __tablename__ = "solicitud_compra_items"

    id = Column(Integer, primary_key=True, index=True)
    solicitud_id = Column(
        Integer,
        ForeignKey("solicitudes_compra.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )
    repuesto_id = Column(
        Integer,
        ForeignKey("repuestos.id"),
        nullable=False,
        index=True,
    )
    descripcion = Column(String(300), nullable=False)
    cantidad = Column(Float, nullable=False, default=1)
    observaciones = Column(Text, nullable=True)
    urgencia = Column(
        String(20),
        nullable=False,
        default="NORMAL",
    )

    solicitud = relationship(
        "PurchaseRequisition",
        back_populates="items",
    )
    repuesto = relationship("Repuesto")


class SupplierInvoice(Base):
    __tablename__ = "facturas_proveedor"

    id = Column(Integer, primary_key=True, index=True)
    numero_interno = Column(
        String(30),
        nullable=False,
        unique=True,
        index=True,
    )
    folio = Column(String(80), nullable=False, index=True)
    tipo_documento = Column(
        String(30),
        nullable=False,
        default="FACTURA",
    )
    proveedor_id = Column(
        Integer,
        ForeignKey("proveedores.id"),
        nullable=False,
        index=True,
    )
    orden_compra_id = Column(
        Integer,
        ForeignKey("ordenes_compra.id"),
        nullable=True,
        index=True,
    )
    fecha_emision = Column(DateTime, nullable=False)
    fecha_vencimiento = Column(
        DateTime,
        nullable=False,
        index=True,
    )
    moneda = Column(
        String(10),
        nullable=False,
        default="CLP",
    )
    neto = Column(Float, nullable=False, default=0)
    iva = Column(Float, nullable=False, default=0)
    total = Column(Float, nullable=False, default=0)
    pagado = Column(Float, nullable=False, default=0)
    saldo = Column(Float, nullable=False, default=0)
    estado = Column(
        String(30),
        nullable=False,
        default="PENDIENTE",
        index=True,
    )
    referencia = Column(String(150), nullable=True)
    observaciones = Column(Text, nullable=True)
    registrado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    proveedor = relationship("Supplier")
    orden_compra = relationship("PurchaseOrder")
    registrado_por = relationship("Usuario")
    pagos = relationship(
        "SupplierPayment",
        back_populates="factura",
        cascade="all, delete-orphan",
        order_by="SupplierPayment.fecha_pago.desc()",
    )


class SupplierPayment(Base):
    __tablename__ = "pagos_proveedor"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(
        String(30),
        nullable=False,
        unique=True,
        index=True,
    )
    factura_id = Column(
        Integer,
        ForeignKey(
            "facturas_proveedor.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )
    fecha_pago = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        index=True,
    )
    monto = Column(Float, nullable=False)
    medio_pago = Column(
        String(40),
        nullable=False,
        default="TRANSFERENCIA",
    )
    banco = Column(String(120), nullable=True)
    referencia = Column(String(150), nullable=True)
    observaciones = Column(Text, nullable=True)
    registrado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    factura = relationship(
        "SupplierInvoice",
        back_populates="pagos",
    )
    registrado_por = relationship("Usuario")


class SupplierPaymentSchedule(Base):
    __tablename__ = "programaciones_pago_proveedor"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(
        String(30),
        nullable=False,
        unique=True,
        index=True,
    )
    factura_id = Column(
        Integer,
        ForeignKey(
            "facturas_proveedor.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )
    fecha_programada = Column(
        DateTime,
        nullable=False,
        index=True,
    )
    monto_programado = Column(Float, nullable=False)
    medio_pago = Column(
        String(40),
        nullable=False,
        default="TRANSFERENCIA",
    )
    banco = Column(String(120), nullable=True)
    cuenta_destino = Column(String(120), nullable=True)
    referencia = Column(String(150), nullable=True)
    observaciones = Column(Text, nullable=True)
    estado = Column(
        String(30),
        nullable=False,
        default="PENDIENTE_APROBACION",
        index=True,
    )
    solicitado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    aprobado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    rechazado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    ejecutado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    motivo_rechazo = Column(Text, nullable=True)
    solicitado_en = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    aprobado_en = Column(DateTime, nullable=True)
    rechazado_en = Column(DateTime, nullable=True)
    ejecutado_en = Column(DateTime, nullable=True)
    pago_id = Column(
        Integer,
        ForeignKey("pagos_proveedor.id"),
        nullable=True,
        unique=True,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    factura = relationship("SupplierInvoice")
    pago = relationship("SupplierPayment")
    solicitado_por = relationship(
        "Usuario",
        foreign_keys=[solicitado_por_id],
    )
    aprobado_por = relationship(
        "Usuario",
        foreign_keys=[aprobado_por_id],
    )
    rechazado_por = relationship(
        "Usuario",
        foreign_keys=[rechazado_por_id],
    )
    ejecutado_por = relationship(
        "Usuario",
        foreign_keys=[ejecutado_por_id],
    )


class BankTransaction(Base):
    __tablename__ = "movimientos_bancarios"

    id = Column(Integer, primary_key=True, index=True)
    cuenta = Column(String(120), nullable=False, index=True)
    banco = Column(String(120), nullable=False, index=True)
    fecha = Column(DateTime, nullable=False, index=True)
    descripcion = Column(String(500), nullable=False)
    referencia = Column(String(180), nullable=True, index=True)
    monto = Column(Float, nullable=False)
    tipo = Column(
        String(20),
        nullable=False,
        default="EGRESO",
        index=True,
    )
    estado = Column(
        String(30),
        nullable=False,
        default="PENDIENTE",
        index=True,
    )
    pago_proveedor_id = Column(
        Integer,
        ForeignKey("pagos_proveedor.id"),
        nullable=True,
        unique=True,
        index=True,
    )
    conciliado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    conciliado_en = Column(DateTime, nullable=True)
    observaciones = Column(Text, nullable=True)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    pago_proveedor = relationship("SupplierPayment")
    conciliado_por = relationship("Usuario")


class PurchasingBudget(Base):
    __tablename__ = "presupuestos_compra"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(180), nullable=False)
    anio = Column(Integer, nullable=False, index=True)
    mes = Column(Integer, nullable=False, index=True)
    proveedor_id = Column(
        Integer,
        ForeignKey("proveedores.id"),
        nullable=True,
        index=True,
    )
    centro_costo = Column(String(150), nullable=True, index=True)
    categoria = Column(String(150), nullable=True, index=True)
    monto_presupuestado = Column(Float, nullable=False, default=0)
    umbral_alerta = Column(Float, nullable=False, default=90)
    estado = Column(
        String(20),
        nullable=False,
        default="ACTIVO",
        index=True,
    )
    observaciones = Column(Text, nullable=True)
    creado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    proveedor = relationship("Supplier")
    creado_por = relationship("Usuario")


class CashFlowScenario(Base):
    __tablename__ = "escenarios_flujo_caja"

    id = Column(Integer, primary_key=True, index=True)
    nombre = Column(String(180), nullable=False)
    descripcion = Column(Text, nullable=True)
    saldo_inicial = Column(Float, nullable=False, default=0)
    horizonte_dias = Column(Integer, nullable=False, default=30)
    estado = Column(
        String(20),
        nullable=False,
        default="ACTIVO",
        index=True,
    )
    creado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    creado_por = relationship("Usuario")
    movimientos = relationship(
        "CashFlowProjectionEntry",
        back_populates="escenario",
        cascade="all, delete-orphan",
        order_by="CashFlowProjectionEntry.fecha.asc()",
    )


class CashFlowProjectionEntry(Base):
    __tablename__ = "movimientos_flujo_caja_proyectado"

    id = Column(Integer, primary_key=True, index=True)
    escenario_id = Column(
        Integer,
        ForeignKey(
            "escenarios_flujo_caja.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )
    fecha = Column(DateTime, nullable=False, index=True)
    tipo = Column(
        String(20),
        nullable=False,
        index=True,
    )
    categoria = Column(String(150), nullable=True)
    descripcion = Column(String(500), nullable=False)
    monto = Column(Float, nullable=False)
    probabilidad = Column(Float, nullable=False, default=100)
    origen = Column(
        String(30),
        nullable=False,
        default="MANUAL",
    )
    referencia = Column(String(180), nullable=True)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    escenario = relationship(
        "CashFlowScenario",
        back_populates="movimientos",
    )


class AccountingAccount(Base):
    __tablename__ = "cuentas_contables"

    id = Column(Integer, primary_key=True, index=True)
    codigo = Column(
        String(30),
        nullable=False,
        unique=True,
        index=True,
    )
    nombre = Column(String(180), nullable=False)
    tipo = Column(
        String(30),
        nullable=False,
        index=True,
    )
    naturaleza = Column(
        String(20),
        nullable=False,
    )
    cuenta_padre_id = Column(
        Integer,
        ForeignKey("cuentas_contables.id"),
        nullable=True,
    )
    permite_movimientos = Column(
        Boolean,
        nullable=False,
        default=True,
    )
    activa = Column(
        Boolean,
        nullable=False,
        default=True,
        index=True,
    )
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )
    updated_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
        onupdate=datetime.utcnow,
    )

    cuenta_padre = relationship(
        "AccountingAccount",
        remote_side=[id],
    )


class AccountingEntry(Base):
    __tablename__ = "asientos_contables"

    id = Column(Integer, primary_key=True, index=True)
    numero = Column(
        String(30),
        nullable=False,
        unique=True,
        index=True,
    )
    fecha = Column(DateTime, nullable=False, index=True)
    glosa = Column(String(500), nullable=False)
    referencia = Column(String(180), nullable=True)
    origen = Column(
        String(50),
        nullable=False,
        default="MANUAL",
        index=True,
    )
    estado = Column(
        String(20),
        nullable=False,
        default="BORRADOR",
        index=True,
    )
    creado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=False,
    )
    contabilizado_por_id = Column(
        Integer,
        ForeignKey("usuarios.id"),
        nullable=True,
    )
    contabilizado_en = Column(DateTime, nullable=True)
    created_at = Column(
        DateTime,
        nullable=False,
        default=datetime.utcnow,
    )

    creado_por = relationship(
        "Usuario",
        foreign_keys=[creado_por_id],
    )
    contabilizado_por = relationship(
        "Usuario",
        foreign_keys=[contabilizado_por_id],
    )
    lineas = relationship(
        "AccountingEntryLine",
        back_populates="asiento",
        cascade="all, delete-orphan",
        order_by="AccountingEntryLine.id.asc()",
    )


class AccountingEntryLine(Base):
    __tablename__ = "lineas_asiento_contable"

    id = Column(Integer, primary_key=True, index=True)
    asiento_id = Column(
        Integer,
        ForeignKey(
            "asientos_contables.id",
            ondelete="CASCADE",
        ),
        nullable=False,
        index=True,
    )
    cuenta_id = Column(
        Integer,
        ForeignKey("cuentas_contables.id"),
        nullable=False,
        index=True,
    )
    descripcion = Column(String(500), nullable=True)
    debe = Column(Float, nullable=False, default=0)
    haber = Column(Float, nullable=False, default=0)
    centro_costo = Column(String(150), nullable=True)

    asiento = relationship(
        "AccountingEntry",
        back_populates="lineas",
    )
    cuenta = relationship("AccountingAccount")
