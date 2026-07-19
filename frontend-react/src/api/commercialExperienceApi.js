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

export async function obtenerSuscripcion() {
  return (await api.get("/commercial-experience/subscription")).data;
}
export async function actualizarSuscripcion(payload) {
  return (await api.put("/commercial-experience/subscription", payload)).data;
}
export async function crearAccesoPermanente(clienteId) {
  return (await api.post("/commercial-experience/portal/permanent", { cliente_id: Number(clienteId) })).data;
}
export async function abrirPortalPermanente(token) {
  return (await api.get(`/commercial-experience/portal/permanent/${encodeURIComponent(token)}`)).data;
}
export async function decidirCotizacionPortal(token, quoteId, payload) {
  return (await api.post(`/commercial-experience/portal/permanent/${encodeURIComponent(token)}/quotes/${quoteId}/decision`, payload)).data;
}
export async function listarComunicaciones(clienteId) {
  return (await api.get(`/commercial-experience/communications/${clienteId}`)).data;
}
export async function registrarComunicacion(payload) {
  return (await api.post("/commercial-experience/communications", payload)).data;
}
