import api from "../api/api";

function unwrap(response) {
  return response?.data?.data ?? response?.data;
}

export async function listarProveedores(params = {}) {
  const response = await api.get("/purchasing/suppliers", {
    params,
  });
  return unwrap(response);
}

export async function crearProveedor(payload) {
  const response = await api.post(
    "/purchasing/suppliers",
    payload,
  );
  return unwrap(response);
}

export async function actualizarProveedor(id, payload) {
  const response = await api.put(
    `/purchasing/suppliers/${id}`,
    payload,
  );
  return unwrap(response);
}

export async function desactivarProveedor(id) {
  const response = await api.delete(
    `/purchasing/suppliers/${id}`,
  );
  return unwrap(response);
}

export async function obtenerCatalogoProveedor(id) {
  const response = await api.get(
    `/purchasing/suppliers/${id}/catalog`,
  );
  return unwrap(response);
}

export async function guardarCatalogoProveedor(id, payload) {
  const response = await api.post(
    `/purchasing/suppliers/${id}/catalog`,
    payload,
  );
  return unwrap(response);
}

export async function eliminarCatalogoProveedor(
  supplierId,
  itemId,
) {
  const response = await api.delete(
    `/purchasing/suppliers/${supplierId}/catalog/${itemId}`,
  );
  return unwrap(response);
}


export async function listarOrdenesCompra(params = {}) {
  const response = await api.get(
    "/purchasing/purchase-orders",
    { params },
  );
  return unwrap(response);
}

export async function obtenerOrdenCompra(id) {
  const response = await api.get(
    `/purchasing/purchase-orders/${id}`,
  );
  return unwrap(response);
}

export async function crearOrdenCompra(payload) {
  const response = await api.post(
    "/purchasing/purchase-orders",
    payload,
  );
  return unwrap(response);
}

export async function actualizarOrdenCompra(id, payload) {
  const response = await api.put(
    `/purchasing/purchase-orders/${id}`,
    payload,
  );
  return unwrap(response);
}

export async function enviarOrdenCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-orders/${id}/send`,
  );
  return unwrap(response);
}

export async function aprobarOrdenCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-orders/${id}/approve`,
  );
  return unwrap(response);
}

export async function anularOrdenCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-orders/${id}/cancel`,
  );
  return unwrap(response);
}


export async function listarRecepcionesCompra(orderId) {
  const response = await api.get(
    `/purchasing/purchase-orders/${orderId}/receipts`,
  );
  return unwrap(response);
}

export async function recibirOrdenCompra(
  orderId,
  payload,
) {
  const response = await api.post(
    `/purchasing/purchase-orders/${orderId}/receipts`,
    payload,
  );
  return unwrap(response);
}


function downloadPdf(response, filename) {
  const url = window.URL.createObjectURL(
    new Blob([response.data], {
      type: "application/pdf",
    }),
  );
  const link = document.createElement("a");

  link.href = url;
  link.setAttribute("download", filename);
  document.body.appendChild(link);
  link.click();
  link.remove();

  window.URL.revokeObjectURL(url);
}

export async function descargarOrdenCompraPdf(
  orderId,
  numero,
) {
  const response = await api.get(
    `/purchasing/purchase-orders/${orderId}/pdf`,
    {
      responseType: "blob",
    },
  );

  downloadPdf(
    response,
    `${numero || "orden_compra"}.pdf`,
  );
}

export async function descargarRecepcionCompraPdf(
  orderId,
  receiptId,
  numero,
) {
  const response = await api.get(
    `/purchasing/purchase-orders/${orderId}`
      + `/receipts/${receiptId}/pdf`,
    {
      responseType: "blob",
    },
  );

  downloadPdf(
    response,
    `${numero || "recepcion_compra"}.pdf`,
  );
}


export async function enviarOrdenCompraCorreo(
  orderId,
  payload,
) {
  const response = await api.post(
    `/purchasing/purchase-orders/${orderId}/email`,
    payload,
  );
  return unwrap(response);
}

export async function listarEnviosOrdenCompra(
  orderId,
) {
  const response = await api.get(
    `/purchasing/purchase-orders/${orderId}/email-history`,
  );
  return unwrap(response);
}


export async function obtenerDashboardCompras() {
  const response = await api.get(
    "/purchasing/dashboard",
  );
  return unwrap(response);
}

export async function obtenerSugerenciasReposicion(
  params = {},
) {
  const response = await api.get(
    "/purchasing/replenishment-suggestions",
    { params },
  );
  return unwrap(response);
}


export async function listarSolicitudesCompra(
  params = {},
) {
  const response = await api.get(
    "/purchasing/purchase-requisitions",
    { params },
  );
  return unwrap(response);
}

export async function obtenerSolicitudCompra(id) {
  const response = await api.get(
    `/purchasing/purchase-requisitions/${id}`,
  );
  return unwrap(response);
}

export async function crearSolicitudCompra(payload) {
  const response = await api.post(
    "/purchasing/purchase-requisitions",
    payload,
  );
  return unwrap(response);
}

export async function actualizarSolicitudCompra(
  id,
  payload,
) {
  const response = await api.put(
    `/purchasing/purchase-requisitions/${id}`,
    payload,
  );
  return unwrap(response);
}

export async function enviarSolicitudCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-requisitions/${id}/submit`,
  );
  return unwrap(response);
}

export async function aprobarSolicitudCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-requisitions/${id}/approve`,
  );
  return unwrap(response);
}

export async function rechazarSolicitudCompra(
  id,
  motivo,
) {
  const response = await api.post(
    `/purchasing/purchase-requisitions/${id}/reject`,
    { motivo },
  );
  return unwrap(response);
}

export async function convertirSolicitudCompra(
  id,
  payload,
) {
  const response = await api.post(
    `/purchasing/purchase-requisitions/${id}/convert`,
    payload,
  );
  return unwrap(response);
}

export async function anularSolicitudCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-requisitions/${id}/cancel`,
  );
  return unwrap(response);
}


export async function listarFacturasProveedor(
  params = {},
) {
  const response = await api.get(
    "/purchasing/accounts-payable/invoices",
    { params },
  );
  return unwrap(response);
}

export async function obtenerFacturaProveedor(id) {
  const response = await api.get(
    `/purchasing/accounts-payable/invoices/${id}`,
  );
  return unwrap(response);
}

export async function crearFacturaProveedor(payload) {
  const response = await api.post(
    "/purchasing/accounts-payable/invoices",
    payload,
  );
  return unwrap(response);
}

export async function registrarPagoProveedor(
  invoiceId,
  payload,
) {
  const response = await api.post(
    `/purchasing/accounts-payable/invoices/${invoiceId}/payments`,
    payload,
  );
  return unwrap(response);
}

export async function anularFacturaProveedor(
  invoiceId,
) {
  const response = await api.post(
    `/purchasing/accounts-payable/invoices/${invoiceId}/cancel`,
  );
  return unwrap(response);
}

export async function obtenerDashboardCuentasPagar() {
  const response = await api.get(
    "/purchasing/accounts-payable/dashboard",
  );
  return unwrap(response);
}


export async function obtenerConciliacionFactura(
  invoiceId,
) {
  const response = await api.get(
    `/purchasing/accounts-payable/invoices/${invoiceId}/three-way-match`,
  );
  return unwrap(response);
}

export async function obtenerResumenConciliacionCompras() {
  const response = await api.get(
    "/purchasing/accounts-payable/three-way-match",
  );
  return unwrap(response);
}


export async function listarProgramacionesPago(
  params = {},
) {
  const response = await api.get(
    "/purchasing/accounts-payable/payment-schedules",
    { params },
  );
  return unwrap(response);
}

export async function crearProgramacionPago(
  payload,
) {
  const response = await api.post(
    "/purchasing/accounts-payable/payment-schedules",
    payload,
  );
  return unwrap(response);
}

export async function aprobarProgramacionPago(
  scheduleId,
) {
  const response = await api.post(
    `/purchasing/accounts-payable/payment-schedules/${scheduleId}/approve`,
  );
  return unwrap(response);
}

export async function rechazarProgramacionPago(
  scheduleId,
  motivo,
) {
  const response = await api.post(
    `/purchasing/accounts-payable/payment-schedules/${scheduleId}/reject`,
    { motivo },
  );
  return unwrap(response);
}

export async function ejecutarProgramacionPago(
  scheduleId,
) {
  const response = await api.post(
    `/purchasing/accounts-payable/payment-schedules/${scheduleId}/execute`,
  );
  return unwrap(response);
}

export async function anularProgramacionPago(
  scheduleId,
) {
  const response = await api.post(
    `/purchasing/accounts-payable/payment-schedules/${scheduleId}/cancel`,
  );
  return unwrap(response);
}

export async function obtenerDashboardProgramacionesPago() {
  const response = await api.get(
    "/purchasing/accounts-payable/payment-schedules-dashboard",
  );
  return unwrap(response);
}


export async function obtenerDashboardTesoreria(
  params = {},
) {
  const response = await api.get(
    "/purchasing/treasury/dashboard",
    { params },
  );
  return unwrap(response);
}


export async function obtenerDashboardConciliacionBancaria() {
  const response = await api.get(
    "/purchasing/bank-reconciliation/dashboard",
  );
  return unwrap(response);
}

export async function crearMovimientoBancario(
  payload,
) {
  const response = await api.post(
    "/purchasing/bank-reconciliation/transactions",
    payload,
  );
  return unwrap(response);
}

export async function obtenerCandidatosConciliacion(
  transactionId,
) {
  const response = await api.get(
    `/purchasing/bank-reconciliation/transactions/${transactionId}/candidates`,
  );
  return unwrap(response);
}

export async function conciliarMovimientoBancario(
  transactionId,
  paymentId,
) {
  const response = await api.post(
    `/purchasing/bank-reconciliation/transactions/${transactionId}/match`,
    { pago_proveedor_id: paymentId },
  );
  return unwrap(response);
}

export async function desconciliarMovimientoBancario(
  transactionId,
) {
  const response = await api.post(
    `/purchasing/bank-reconciliation/transactions/${transactionId}/unmatch`,
  );
  return unwrap(response);
}


export async function obtenerReporteMensualCompras(
  period,
) {
  const response = await api.get(
    "/purchasing/reports/monthly",
    {
      params: { period },
    },
  );
  return unwrap(response);
}


export async function listarPresupuestosCompra(
  params = {},
) {
  const response = await api.get(
    "/purchasing/budgets",
    { params },
  );
  return unwrap(response);
}

export async function crearPresupuestoCompra(
  payload,
) {
  const response = await api.post(
    "/purchasing/budgets",
    payload,
  );
  return unwrap(response);
}

export async function actualizarPresupuestoCompra(
  budgetId,
  payload,
) {
  const response = await api.put(
    `/purchasing/budgets/${budgetId}`,
    payload,
  );
  return unwrap(response);
}

export async function desactivarPresupuestoCompra(
  budgetId,
) {
  const response = await api.post(
    `/purchasing/budgets/${budgetId}/deactivate`,
  );
  return unwrap(response);
}

export async function obtenerControlPresupuestario(
  params,
) {
  const response = await api.get(
    "/purchasing/budgets/dashboard",
    { params },
  );
  return unwrap(response);
}


export async function listarEscenariosFlujoCaja() {
  const response = await api.get(
    "/purchasing/cash-flow/scenarios",
  );
  return unwrap(response);
}

export async function crearEscenarioFlujoCaja(
  payload,
) {
  const response = await api.post(
    "/purchasing/cash-flow/scenarios",
    payload,
  );
  return unwrap(response);
}

export async function agregarMovimientoFlujoCaja(
  scenarioId,
  payload,
) {
  const response = await api.post(
    `/purchasing/cash-flow/scenarios/${scenarioId}/entries`,
    payload,
  );
  return unwrap(response);
}

export async function eliminarMovimientoFlujoCaja(
  scenarioId,
  entryId,
) {
  const response = await api.delete(
    `/purchasing/cash-flow/scenarios/${scenarioId}/entries/${entryId}`,
  );
  return unwrap(response);
}

export async function obtenerProyeccionFlujoCaja(
  scenarioId,
  params = {},
) {
  const response = await api.get(
    `/purchasing/cash-flow/scenarios/${scenarioId}/projection`,
    { params },
  );
  return unwrap(response);
}


export async function listarCuentasContables(
  params = {},
) {
  const response = await api.get(
    "/purchasing/accounting/accounts",
    { params },
  );
  return unwrap(response);
}

export async function crearCuentaContable(
  payload,
) {
  const response = await api.post(
    "/purchasing/accounting/accounts",
    payload,
  );
  return unwrap(response);
}

export async function listarAsientosContables(
  params = {},
) {
  const response = await api.get(
    "/purchasing/accounting/entries",
    { params },
  );
  return unwrap(response);
}

export async function crearAsientoContable(
  payload,
) {
  const response = await api.post(
    "/purchasing/accounting/entries",
    payload,
  );
  return unwrap(response);
}

export async function contabilizarAsiento(
  entryId,
) {
  const response = await api.post(
    `/purchasing/accounting/entries/${entryId}/post`,
  );
  return unwrap(response);
}

export async function anularAsiento(
  entryId,
) {
  const response = await api.post(
    `/purchasing/accounting/entries/${entryId}/cancel`,
  );
  return unwrap(response);
}

export async function obtenerBalanceComprobacion(
  params,
) {
  const response = await api.get(
    "/purchasing/accounting/trial-balance",
    { params },
  );
  return unwrap(response);
}

export async function obtenerLibroMayor(
  accountId,
  params,
) {
  const response = await api.get(
    `/purchasing/accounting/ledger/${accountId}`,
    { params },
  );
  return unwrap(response);
}
