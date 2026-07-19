from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator


class SupplierBase(BaseModel):
    rut: str = Field(min_length=7, max_length=20)
    razon_social: str = Field(min_length=2, max_length=200)
    nombre_fantasia: str | None = Field(default=None, max_length=200)
    giro: str | None = Field(default=None, max_length=200)
    contacto: str | None = Field(default=None, max_length=150)
    telefono: str | None = Field(default=None, max_length=40)
    email: EmailStr | None = None
    sitio_web: str | None = Field(default=None, max_length=250)
    direccion: str | None = Field(default=None, max_length=300)
    comuna: str | None = Field(default=None, max_length=100)
    ciudad: str | None = Field(default=None, max_length=100)
    region: str | None = Field(default=None, max_length=100)
    banco: str | None = Field(default=None, max_length=120)
    tipo_cuenta: str | None = Field(default=None, max_length=80)
    numero_cuenta: str | None = Field(default=None, max_length=100)
    condicion_pago: str | None = Field(default=None, max_length=120)
    dias_credito: int = Field(default=0, ge=0, le=365)
    plazo_entrega_dias: int = Field(default=0, ge=0, le=365)
    observaciones: str | None = Field(default=None, max_length=4000)
    activo: bool = True

    @field_validator("rut", "razon_social")
    @classmethod
    def normalize_required(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("El campo es obligatorio.")
        return value.upper() if "." in value or "-" in value else value


class SupplierCreate(SupplierBase):
    pass


class SupplierUpdate(BaseModel):
    rut: str | None = Field(default=None, min_length=7, max_length=20)
    razon_social: str | None = Field(default=None, min_length=2, max_length=200)
    nombre_fantasia: str | None = None
    giro: str | None = None
    contacto: str | None = None
    telefono: str | None = None
    email: EmailStr | None = None
    sitio_web: str | None = None
    direccion: str | None = None
    comuna: str | None = None
    ciudad: str | None = None
    region: str | None = None
    banco: str | None = None
    tipo_cuenta: str | None = None
    numero_cuenta: str | None = None
    condicion_pago: str | None = None
    dias_credito: int | None = Field(default=None, ge=0, le=365)
    plazo_entrega_dias: int | None = Field(default=None, ge=0, le=365)
    observaciones: str | None = None
    activo: bool | None = None


class SupplierRead(SupplierBase):
    id: int
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SupplierPartCreate(BaseModel):
    repuesto_id: int = Field(gt=0)
    codigo_proveedor: str | None = Field(default=None, max_length=100)
    precio_ultimo: float = Field(default=0, ge=0)
    plazo_entrega_dias: int = Field(default=0, ge=0, le=365)
    compra_minima: float = Field(default=1, gt=0)
    es_preferido: bool = False
    observaciones: str | None = Field(default=None, max_length=2000)


class PartSummary(BaseModel):
    id: int
    codigo: str
    nombre: str
    marca: str | None
    stock: float
    model_config = ConfigDict(from_attributes=True)


class SupplierPartRead(BaseModel):
    id: int
    proveedor_id: int
    repuesto_id: int
    codigo_proveedor: str | None
    precio_ultimo: float
    plazo_entrega_dias: int
    compra_minima: float
    es_preferido: bool
    observaciones: str | None
    updated_at: datetime
    repuesto: PartSummary

    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderItemCreate(BaseModel):
    repuesto_id: int = Field(gt=0)
    descripcion: str = Field(min_length=2, max_length=300)
    cantidad: float = Field(gt=0)
    precio_unitario: float = Field(ge=0)
    descuento: float = Field(default=0, ge=0)


class PurchaseOrderCreate(BaseModel):
    proveedor_id: int = Field(gt=0)
    fecha_entrega_estimada: datetime | None = None
    observaciones: str | None = Field(default=None, max_length=4000)
    descuento: float = Field(default=0, ge=0)
    items: list[PurchaseOrderItemCreate] = Field(min_length=1)


class PurchaseOrderUpdate(BaseModel):
    proveedor_id: int | None = Field(default=None, gt=0)
    fecha_entrega_estimada: datetime | None = None
    observaciones: str | None = Field(default=None, max_length=4000)
    descuento: float | None = Field(default=None, ge=0)
    items: list[PurchaseOrderItemCreate] | None = None


class PurchaseOrderItemRead(BaseModel):
    id: int
    repuesto_id: int
    descripcion: str
    cantidad: float
    precio_unitario: float
    descuento: float
    total: float
    cantidad_recibida: float
    cantidad_pendiente: float = 0
    repuesto: PartSummary

    model_config = ConfigDict(from_attributes=True)


class SupplierSummary(BaseModel):
    id: int
    rut: str
    razon_social: str

    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderRead(BaseModel):
    id: int
    numero: str
    proveedor_id: int
    estado: str
    fecha_emision: datetime
    fecha_entrega_estimada: datetime | None
    moneda: str
    observaciones: str | None
    subtotal: float
    descuento: float
    iva: float
    total: float
    created_at: datetime
    updated_at: datetime
    proveedor: SupplierSummary
    items: list[PurchaseOrderItemRead] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class PurchaseReceiptItemCreate(BaseModel):
    orden_item_id: int = Field(gt=0)
    cantidad: float = Field(gt=0)


class PurchaseReceiptCreate(BaseModel):
    documento_referencia: str | None = Field(
        default=None,
        max_length=120,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )
    items: list[PurchaseReceiptItemCreate] = Field(
        min_length=1,
    )


class PurchaseReceiptItemRead(BaseModel):
    id: int
    orden_item_id: int
    repuesto_id: int
    cantidad: float
    costo_unitario: float
    stock_anterior: float
    stock_nuevo: float
    repuesto: PartSummary

    model_config = ConfigDict(from_attributes=True)


class PurchaseReceiptRead(BaseModel):
    id: int
    numero: str
    orden_compra_id: int
    fecha_recepcion: datetime
    documento_referencia: str | None
    observaciones: str | None
    recibido_por_id: int
    created_at: datetime
    items: list[PurchaseReceiptItemRead] = Field(
        default_factory=list,
    )

    model_config = ConfigDict(from_attributes=True)


class PurchaseOrderEmailSend(BaseModel):
    destinatario: EmailStr
    copia: list[EmailStr] = Field(default_factory=list)
    asunto: str | None = Field(default=None, max_length=300)
    mensaje: str | None = Field(default=None, max_length=5000)


class PurchaseOrderEmailRead(BaseModel):
    id: int
    orden_compra_id: int
    destinatario: str
    copia: str | None
    asunto: str
    mensaje: str | None
    estado: str
    error: str | None
    enviado_por_id: int
    enviado_en: datetime

    model_config = ConfigDict(from_attributes=True)


class PurchasingDashboardSummary(BaseModel):
    proveedores_activos: int
    ordenes_borrador: int
    ordenes_enviadas: int
    ordenes_aprobadas: int
    ordenes_recepcion_parcial: int
    ordenes_pendientes_recepcion: int
    compras_mes: float
    stock_critico: int
    sin_stock: int


class ReplenishmentSuggestionRead(BaseModel):
    repuesto_id: int
    codigo: str
    nombre: str
    marca: str | None = None
    stock_actual: float
    stock_minimo: float
    stock_maximo: float | None = None
    cantidad_sugerida: float
    proveedor_preferido_id: int | None = None
    proveedor_preferido: str | None = None
    precio_referencia: float | None = None
    plazo_entrega_dias: int | None = None


class PurchasingDashboardRead(BaseModel):
    resumen: PurchasingDashboardSummary
    reposicion: list[ReplenishmentSuggestionRead] = Field(
        default_factory=list
    )


class PurchaseRequisitionItemCreate(BaseModel):
    repuesto_id: int = Field(gt=0)
    descripcion: str = Field(min_length=2, max_length=300)
    cantidad: float = Field(gt=0)
    observaciones: str | None = Field(
        default=None,
        max_length=2000,
    )
    urgencia: str = Field(
        default="NORMAL",
        pattern="^(NORMAL|ALTA|CRITICA)$",
    )


class PurchaseRequisitionCreate(BaseModel):
    prioridad: str = Field(
        default="NORMAL",
        pattern="^(NORMAL|ALTA|CRITICA)$",
    )
    centro_costo: str | None = Field(
        default=None,
        max_length=150,
    )
    motivo: str = Field(min_length=5, max_length=500)
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )
    items: list[PurchaseRequisitionItemCreate] = Field(
        min_length=1,
    )


class PurchaseRequisitionUpdate(BaseModel):
    prioridad: str | None = Field(
        default=None,
        pattern="^(NORMAL|ALTA|CRITICA)$",
    )
    centro_costo: str | None = Field(
        default=None,
        max_length=150,
    )
    motivo: str | None = Field(
        default=None,
        min_length=5,
        max_length=500,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )
    items: list[PurchaseRequisitionItemCreate] | None = None


class PurchaseRequisitionReject(BaseModel):
    motivo: str = Field(min_length=5, max_length=2000)


class PurchaseRequisitionConvert(BaseModel):
    proveedor_id: int = Field(gt=0)
    fecha_entrega_estimada: datetime | None = None
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )


class PurchaseRequisitionItemRead(BaseModel):
    id: int
    repuesto_id: int
    descripcion: str
    cantidad: float
    observaciones: str | None
    urgencia: str
    repuesto: PartSummary

    model_config = ConfigDict(from_attributes=True)


class PurchaseRequisitionRead(BaseModel):
    id: int
    numero: str
    estado: str
    prioridad: str
    centro_costo: str | None
    motivo: str
    observaciones: str | None
    solicitado_por_id: int
    aprobado_por_id: int | None
    rechazado_por_id: int | None
    convertido_por_id: int | None
    orden_compra_id: int | None
    work_order_id: int | None = None
    motivo_rechazo: str | None
    solicitada_en: datetime | None
    aprobada_en: datetime | None
    rechazada_en: datetime | None
    convertida_en: datetime | None
    created_at: datetime
    updated_at: datetime
    items: list[PurchaseRequisitionItemRead] = Field(
        default_factory=list,
    )

    model_config = ConfigDict(from_attributes=True)


class SupplierInvoiceCreate(BaseModel):
    folio: str = Field(min_length=1, max_length=80)
    tipo_documento: str = Field(
        default="FACTURA",
        pattern="^(FACTURA|FACTURA_EXENTA|NOTA_DEBITO)$",
    )
    proveedor_id: int = Field(gt=0)
    orden_compra_id: int | None = Field(default=None, gt=0)
    fecha_emision: datetime
    fecha_vencimiento: datetime
    neto: float = Field(ge=0)
    iva: float = Field(ge=0)
    total: float = Field(gt=0)
    referencia: str | None = Field(
        default=None,
        max_length=150,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )


class SupplierInvoiceUpdate(BaseModel):
    folio: str | None = Field(
        default=None,
        min_length=1,
        max_length=80,
    )
    tipo_documento: str | None = Field(
        default=None,
        pattern="^(FACTURA|FACTURA_EXENTA|NOTA_DEBITO)$",
    )
    proveedor_id: int | None = Field(default=None, gt=0)
    orden_compra_id: int | None = Field(default=None, gt=0)
    fecha_emision: datetime | None = None
    fecha_vencimiento: datetime | None = None
    neto: float | None = Field(default=None, ge=0)
    iva: float | None = Field(default=None, ge=0)
    total: float | None = Field(default=None, gt=0)
    referencia: str | None = Field(
        default=None,
        max_length=150,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=4000,
    )


class SupplierPaymentCreate(BaseModel):
    fecha_pago: datetime | None = None
    monto: float = Field(gt=0)
    medio_pago: str = Field(
        default="TRANSFERENCIA",
        pattern=(
            "^(TRANSFERENCIA|EFECTIVO|CHEQUE|"
            "TARJETA|OTRO)$"
        ),
    )
    banco: str | None = Field(default=None, max_length=120)
    referencia: str | None = Field(
        default=None,
        max_length=150,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=2000,
    )


class SupplierPaymentRead(BaseModel):
    id: int
    numero: str
    factura_id: int
    fecha_pago: datetime
    monto: float
    medio_pago: str
    banco: str | None
    referencia: str | None
    observaciones: str | None
    registrado_por_id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SupplierInvoiceRead(BaseModel):
    id: int
    numero_interno: str
    folio: str
    tipo_documento: str
    proveedor_id: int
    orden_compra_id: int | None
    fecha_emision: datetime
    fecha_vencimiento: datetime
    moneda: str
    neto: float
    iva: float
    total: float
    pagado: float
    saldo: float
    estado: str
    referencia: str | None
    observaciones: str | None
    registrado_por_id: int
    created_at: datetime
    updated_at: datetime
    proveedor: SupplierSummary
    pagos: list[SupplierPaymentRead] = Field(
        default_factory=list,
    )

    model_config = ConfigDict(from_attributes=True)


class AccountsPayableSummary(BaseModel):
    total_pendiente: float
    total_vencido: float
    vence_7_dias: float
    facturas_pendientes: int
    facturas_vencidas: int
    facturas_pagadas_mes: int
    pagos_mes: float


class AccountsPayableDashboardRead(BaseModel):
    resumen: AccountsPayableSummary
    proximos_vencimientos: list[SupplierInvoiceRead] = Field(
        default_factory=list,
    )


class ThreeWayMatchLineRead(BaseModel):
    orden_item_id: int
    repuesto_id: int
    codigo: str
    descripcion: str
    cantidad_ordenada: float
    cantidad_recibida: float
    cantidad_pendiente: float
    precio_unitario_oc: float
    total_oc: float
    estado_cantidad: str


class ThreeWayMatchRead(BaseModel):
    factura_id: int
    factura_folio: str
    factura_total: float
    orden_compra_id: int | None
    orden_numero: str | None
    orden_total: float
    total_recibido_valorizado: float
    diferencia_factura_oc: float
    diferencia_factura_recepcion: float
    porcentaje_diferencia_oc: float
    porcentaje_diferencia_recepcion: float
    recepcion_completa: bool
    proveedor_coincide: bool
    resultado: str
    observaciones: list[str] = Field(default_factory=list)
    lineas: list[ThreeWayMatchLineRead] = Field(
        default_factory=list,
    )


class ThreeWayMatchSummary(BaseModel):
    conciliadas: int
    con_advertencias: int
    bloqueadas: int
    sin_orden_compra: int
    monto_con_diferencias: float
    resultados: list[ThreeWayMatchRead] = Field(
        default_factory=list,
    )


class SupplierPaymentScheduleCreate(BaseModel):
    factura_id: int = Field(gt=0)
    fecha_programada: datetime
    monto_programado: float = Field(gt=0)
    medio_pago: str = Field(
        default="TRANSFERENCIA",
        pattern=(
            "^(TRANSFERENCIA|EFECTIVO|CHEQUE|"
            "TARJETA|OTRO)$"
        ),
    )
    banco: str | None = Field(
        default=None,
        max_length=120,
    )
    cuenta_destino: str | None = Field(
        default=None,
        max_length=120,
    )
    referencia: str | None = Field(
        default=None,
        max_length=150,
    )
    observaciones: str | None = Field(
        default=None,
        max_length=2000,
    )


class SupplierPaymentScheduleReject(BaseModel):
    motivo: str = Field(
        min_length=5,
        max_length=2000,
    )


class SupplierPaymentScheduleRead(BaseModel):
    id: int
    numero: str
    factura_id: int
    fecha_programada: datetime
    monto_programado: float
    medio_pago: str
    banco: str | None
    cuenta_destino: str | None
    referencia: str | None
    observaciones: str | None
    estado: str
    solicitado_por_id: int
    aprobado_por_id: int | None
    rechazado_por_id: int | None
    ejecutado_por_id: int | None
    motivo_rechazo: str | None
    solicitado_en: datetime
    aprobado_en: datetime | None
    rechazado_en: datetime | None
    ejecutado_en: datetime | None
    pago_id: int | None
    created_at: datetime
    updated_at: datetime
    factura: SupplierInvoiceRead

    model_config = ConfigDict(from_attributes=True)


class PaymentScheduleDashboardSummary(BaseModel):
    pendientes_aprobacion: int
    aprobados: int
    programados_hoy: int
    vencidos_sin_ejecutar: int
    monto_pendiente_aprobacion: float
    monto_aprobado: float
    monto_programado_semana: float


class PaymentScheduleDashboardRead(BaseModel):
    resumen: PaymentScheduleDashboardSummary
    programaciones: list[
        SupplierPaymentScheduleRead
    ] = Field(default_factory=list)


class TreasuryDailyFlowRead(BaseModel):
    fecha: str
    pendiente_facturas: float
    pagos_programados: float
    pagos_aprobados: float
    pagos_ejecutados: float
    salida_proyectada: float


class TreasurySupplierExposureRead(BaseModel):
    proveedor_id: int
    proveedor: str
    pendiente: float
    vencido: float
    programado: float
    facturas_abiertas: int


class TreasuryDashboardSummary(BaseModel):
    cuentas_por_pagar: float
    deuda_vencida: float
    pagos_programados_7_dias: float
    pagos_programados_30_dias: float
    pagos_ejecutados_mes: float
    facturas_abiertas: int
    proveedores_con_deuda: int


class TreasuryDashboardRead(BaseModel):
    resumen: TreasuryDashboardSummary
    flujo_diario: list[TreasuryDailyFlowRead] = Field(
        default_factory=list
    )
    exposicion_proveedores: list[
        TreasurySupplierExposureRead
    ] = Field(default_factory=list)


class BankTransactionCreate(BaseModel):
    cuenta: str = Field(min_length=2, max_length=120)
    banco: str = Field(min_length=2, max_length=120)
    fecha: datetime
    descripcion: str = Field(min_length=2, max_length=500)
    referencia: str | None = Field(default=None, max_length=180)
    monto: float
    tipo: str = Field(
        default="EGRESO",
        pattern="^(INGRESO|EGRESO)$",
    )
    observaciones: str | None = Field(
        default=None,
        max_length=2000,
    )


class BankTransactionMatch(BaseModel):
    pago_proveedor_id: int = Field(gt=0)


class BankTransactionRead(BaseModel):
    id: int
    cuenta: str
    banco: str
    fecha: datetime
    descripcion: str
    referencia: str | None
    monto: float
    tipo: str
    estado: str
    pago_proveedor_id: int | None
    conciliado_por_id: int | None
    conciliado_en: datetime | None
    observaciones: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class BankReconciliationCandidateRead(BaseModel):
    pago_id: int
    numero_pago: str
    factura_folio: str
    proveedor: str
    fecha_pago: datetime
    monto: float
    referencia: str | None
    diferencia_monto: float
    diferencia_dias: int
    puntaje: float


class BankReconciliationDashboardSummary(BaseModel):
    movimientos_pendientes: int
    movimientos_conciliados: int
    movimientos_observados: int
    monto_pendiente: float
    monto_conciliado_mes: float
    pagos_sin_conciliar: int


class BankReconciliationDashboardRead(BaseModel):
    resumen: BankReconciliationDashboardSummary
    movimientos: list[BankTransactionRead] = Field(
        default_factory=list
    )


class MonthlyPurchasingReportSummary(BaseModel):
    periodo: str
    compras_emitidas: float
    facturado_proveedores: float
    pagos_ejecutados: float
    saldo_pendiente: float
    deuda_vencida: float
    movimientos_bancarios_conciliados: float
    ordenes_emitidas: int
    facturas_registradas: int
    pagos_registrados: int


class MonthlySupplierReportRead(BaseModel):
    proveedor_id: int
    proveedor: str
    compras: float
    facturado: float
    pagado: float
    saldo: float
    facturas: int


class MonthlyPurchasingReportRead(BaseModel):
    resumen: MonthlyPurchasingReportSummary
    proveedores: list[MonthlySupplierReportRead] = Field(
        default_factory=list
    )


class PurchasingBudgetCreate(BaseModel):
    nombre: str = Field(min_length=3, max_length=180)
    anio: int = Field(ge=2020, le=2100)
    mes: int = Field(ge=1, le=12)
    proveedor_id: int | None = Field(default=None, gt=0)
    centro_costo: str | None = Field(default=None, max_length=150)
    categoria: str | None = Field(default=None, max_length=150)
    monto_presupuestado: float = Field(gt=0)
    umbral_alerta: float = Field(default=90, ge=1, le=100)
    observaciones: str | None = Field(
        default=None,
        max_length=3000,
    )


class PurchasingBudgetUpdate(BaseModel):
    nombre: str | None = Field(
        default=None,
        min_length=3,
        max_length=180,
    )
    proveedor_id: int | None = Field(default=None, gt=0)
    centro_costo: str | None = Field(default=None, max_length=150)
    categoria: str | None = Field(default=None, max_length=150)
    monto_presupuestado: float | None = Field(default=None, gt=0)
    umbral_alerta: float | None = Field(default=None, ge=1, le=100)
    estado: str | None = Field(
        default=None,
        pattern="^(ACTIVO|INACTIVO)$",
    )
    observaciones: str | None = Field(
        default=None,
        max_length=3000,
    )


class PurchasingBudgetRead(BaseModel):
    id: int
    nombre: str
    anio: int
    mes: int
    proveedor_id: int | None
    centro_costo: str | None
    categoria: str | None
    monto_presupuestado: float
    umbral_alerta: float
    estado: str
    observaciones: str | None
    creado_por_id: int
    created_at: datetime
    updated_at: datetime
    proveedor: SupplierSummary | None = None

    model_config = ConfigDict(from_attributes=True)


class BudgetControlLineRead(BaseModel):
    presupuesto_id: int
    nombre: str
    proveedor: str | None
    centro_costo: str | None
    categoria: str | None
    presupuestado: float
    ejecutado: float
    disponible: float
    porcentaje_ejecucion: float
    estado_control: str


class BudgetControlSummary(BaseModel):
    periodo: str
    presupuestado_total: float
    ejecutado_total: float
    disponible_total: float
    porcentaje_ejecucion: float
    partidas_normales: int
    partidas_en_alerta: int
    partidas_excedidas: int


class BudgetControlDashboardRead(BaseModel):
    resumen: BudgetControlSummary
    partidas: list[BudgetControlLineRead] = Field(
        default_factory=list
    )


class CashFlowProjectionEntryCreate(BaseModel):
    fecha: datetime
    tipo: str = Field(
        pattern="^(INGRESO|EGRESO)$",
    )
    categoria: str | None = Field(
        default=None,
        max_length=150,
    )
    descripcion: str = Field(
        min_length=3,
        max_length=500,
    )
    monto: float = Field(gt=0)
    probabilidad: float = Field(
        default=100,
        ge=0,
        le=100,
    )
    referencia: str | None = Field(
        default=None,
        max_length=180,
    )


class CashFlowProjectionEntryRead(BaseModel):
    id: int
    escenario_id: int
    fecha: datetime
    tipo: str
    categoria: str | None
    descripcion: str
    monto: float
    probabilidad: float
    origen: str
    referencia: str | None
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class CashFlowScenarioCreate(BaseModel):
    nombre: str = Field(min_length=3, max_length=180)
    descripcion: str | None = Field(
        default=None,
        max_length=3000,
    )
    saldo_inicial: float = 0
    horizonte_dias: int = Field(
        default=30,
        ge=7,
        le=365,
    )


class CashFlowScenarioRead(BaseModel):
    id: int
    nombre: str
    descripcion: str | None
    saldo_inicial: float
    horizonte_dias: int
    estado: str
    creado_por_id: int
    created_at: datetime
    updated_at: datetime
    movimientos: list[
        CashFlowProjectionEntryRead
    ] = Field(default_factory=list)

    model_config = ConfigDict(from_attributes=True)


class CashFlowProjectionDayRead(BaseModel):
    fecha: str
    ingresos: float
    egresos: float
    flujo_neto: float
    saldo_proyectado: float
    deficit: bool


class CashFlowProjectionSummary(BaseModel):
    escenario_id: int
    escenario: str
    saldo_inicial: float
    ingresos_proyectados: float
    egresos_proyectados: float
    saldo_final_proyectado: float
    saldo_minimo_proyectado: float
    dias_en_deficit: int
    primera_fecha_deficit: str | None


class CashFlowProjectionRead(BaseModel):
    resumen: CashFlowProjectionSummary
    flujo_diario: list[
        CashFlowProjectionDayRead
    ] = Field(default_factory=list)


class AccountingAccountCreate(BaseModel):
    codigo: str = Field(min_length=1, max_length=30)
    nombre: str = Field(min_length=3, max_length=180)
    tipo: str = Field(
        pattern=(
            "^(ACTIVO|PASIVO|PATRIMONIO|"
            "INGRESO|GASTO|ORDEN)$"
        ),
    )
    naturaleza: str = Field(
        pattern="^(DEUDORA|ACREEDORA)$",
    )
    cuenta_padre_id: int | None = Field(
        default=None,
        gt=0,
    )
    permite_movimientos: bool = True


class AccountingAccountRead(BaseModel):
    id: int
    codigo: str
    nombre: str
    tipo: str
    naturaleza: str
    cuenta_padre_id: int | None
    permite_movimientos: bool
    activa: bool
    created_at: datetime
    updated_at: datetime

    model_config = ConfigDict(from_attributes=True)


class AccountingEntryLineCreate(BaseModel):
    cuenta_id: int = Field(gt=0)
    descripcion: str | None = Field(
        default=None,
        max_length=500,
    )
    debe: float = Field(default=0, ge=0)
    haber: float = Field(default=0, ge=0)
    centro_costo: str | None = Field(
        default=None,
        max_length=150,
    )


class AccountingEntryCreate(BaseModel):
    fecha: datetime
    glosa: str = Field(min_length=3, max_length=500)
    referencia: str | None = Field(
        default=None,
        max_length=180,
    )
    origen: str = Field(
        default="MANUAL",
        max_length=50,
    )
    lineas: list[AccountingEntryLineCreate] = Field(
        min_length=2,
    )


class AccountingEntryLineRead(BaseModel):
    id: int
    asiento_id: int
    cuenta_id: int
    descripcion: str | None
    debe: float
    haber: float
    centro_costo: str | None
    cuenta: AccountingAccountRead

    model_config = ConfigDict(from_attributes=True)


class AccountingEntryRead(BaseModel):
    id: int
    numero: str
    fecha: datetime
    glosa: str
    referencia: str | None
    origen: str
    estado: str
    creado_por_id: int
    contabilizado_por_id: int | None
    contabilizado_en: datetime | None
    created_at: datetime
    lineas: list[AccountingEntryLineRead] = Field(
        default_factory=list,
    )

    model_config = ConfigDict(from_attributes=True)


class TrialBalanceLineRead(BaseModel):
    cuenta_id: int
    codigo: str
    nombre: str
    tipo: str
    debitos: float
    creditos: float
    saldo_deudor: float
    saldo_acreedor: float


class TrialBalanceSummary(BaseModel):
    fecha_desde: str
    fecha_hasta: str
    total_debitos: float
    total_creditos: float
    diferencia: float
    cuadrado: bool


class TrialBalanceRead(BaseModel):
    resumen: TrialBalanceSummary
    cuentas: list[TrialBalanceLineRead] = Field(
        default_factory=list,
    )


class GeneralLedgerLineRead(BaseModel):
    fecha: datetime
    asiento_numero: str
    glosa: str
    debe: float
    haber: float
    saldo: float
