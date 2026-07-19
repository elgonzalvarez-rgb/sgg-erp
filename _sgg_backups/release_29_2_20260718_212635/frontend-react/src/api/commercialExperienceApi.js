import api from "./api";

export async function obtenerResumenComercial() {
  const { data } = await api.get("/commercial-experience/summary");
  return data;
}

export async function obtenerPortalCliente(clienteId) {
  const { data } = await api.get(
    `/commercial-experience/customers/${clienteId}/portal`,
  );
  return data;
}

export async function previsualizarNotificacion(payload) {
  const { data } = await api.post(
    "/commercial-experience/notifications/preview",
    payload,
  );
  return data;
}

export async function obtenerRentabilidad() {
  const { data } = await api.get("/commercial-experience/profitability");
  return data;
}

export async function actualizarCostosRentabilidad(workOrderId, payload) {
  const { data } = await api.put(`/commercial-experience/profitability/work-orders/${workOrderId}`, payload);
  return data;
}

export async function crearAccesoPortal(payload) {
  const { data } = await api.post("/commercial-experience/portal/access", payload);
  return data;
}

export async function abrirPortalPublico(token) {
  const { data } = await api.get(`/commercial-experience/portal/public/${encodeURIComponent(token)}`);
  return data;
}

export async function obtenerReporteEjecutivo(params = {}) {
  const { data } = await api.get("/commercial-experience/executive-report", { params });
  return data;
}

export async function descargarReporteEjecutivo(format, params = {}) {
  return (await api.get(`/commercial-experience/executive-report/export.${format}`, { params, responseType: "blob" })).data;
}

export async function listarMantenimientoPreventivo() {
  const { data } = await api.get("/commercial-experience/maintenance/preventive");
  return data;
}

export async function actualizarPlanPreventivo(vehicleId, payload) {
  const { data } = await api.put(`/commercial-experience/maintenance/preventive/${vehicleId}`, payload);
  return data;
}

export async function completarVisitaPreventiva(vehicleId, payload) {
  const { data } = await api.post(`/commercial-experience/maintenance/preventive/${vehicleId}/complete`, payload);
  return data;
}
