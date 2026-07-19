import api from "./api";

function unwrap(response) {
  return response?.data?.data ?? response?.data;
}

export async function listarOrdenesTrabajo(params = {}) {
  const response = await api.get("/work-orders/", { params });
  return unwrap(response);
}

export async function obtenerOrdenTrabajo(id) {
  const response = await api.get(`/work-orders/${id}`);
  return unwrap(response);
}

export async function tomarOrdenTrabajo(id) {
  const response = await api.post(`/work-orders/${id}/claim`);
  return unwrap(response);
}

export async function obtenerTransicionesOrden(id) {
  const response = await api.get(`/work-orders/${id}/transitions`);
  return unwrap(response);
}

export async function listarMecanicos() {
  const response = await api.get("/work-orders/mechanics");
  return unwrap(response);
}

export async function asignarMecanico(id, payload) {
  const response = await api.patch(`/work-orders/${id}/mechanic`, payload);
  return unwrap(response);
}

export async function cambiarEstadoOrden(id, payload) {
  const response = await api.patch(`/work-orders/${id}/status`, payload);
  return unwrap(response);
}

export async function actualizarDiagnostico(id, payload) {
  const response = await api.patch(`/work-orders/${id}/diagnosis`, payload);
  return unwrap(response);
}

export async function agregarManoObra(id, payload) {
  const response = await api.post(`/work-orders/${id}/labor`, payload);
  return unwrap(response);
}

export async function eliminarManoObra(id, itemId) {
  const response = await api.delete(`/work-orders/${id}/labor/${itemId}`);
  return unwrap(response);
}

export async function agregarRepuesto(id, payload) {
  const response = await api.post(`/work-orders/${id}/parts`, payload);
  return unwrap(response);
}

export async function eliminarRepuesto(id, itemId) {
  const response = await api.delete(`/work-orders/${id}/parts/${itemId}`);
  return unwrap(response);
}

export async function actualizarDescuento(id, descuento) {
  const response = await api.patch(`/work-orders/${id}/discount`, {
    descuento,
  });
  return unwrap(response);
}


export async function obtenerEjecucionOrden(id) {
  const response = await api.get(`/work-orders/${id}/execution`);
  return unwrap(response);
}

export async function iniciarEjecucionOrden(id, comentario = null) {
  const response = await api.post(`/work-orders/${id}/execution/start`, { comentario });
  return unwrap(response);
}

export async function pausarEjecucionOrden(id, comentario = null) {
  const response = await api.post(`/work-orders/${id}/execution/pause`, { comentario });
  return unwrap(response);
}

export async function reanudarEjecucionOrden(id, comentario = null) {
  const response = await api.post(`/work-orders/${id}/execution/resume`, { comentario });
  return unwrap(response);
}

export async function finalizarEjecucionOrden(id, comentario = null) {
  const response = await api.post(`/work-orders/${id}/execution/finish`, { comentario });
  return unwrap(response);
}

export async function agregarBitacoraTecnica(id, comentario) {
  const response = await api.post(`/work-orders/${id}/technical-log`, { comentario });
  return unwrap(response);
}

export async function obtenerCierreTecnico(id) { return unwrap(await api.get(`/work-orders/${id}/technical-closure`)); }
export async function guardarCierreTecnico(id, payload) { return unwrap(await api.put(`/work-orders/${id}/technical-closure`, payload)); }
export async function enviarCierreTecnico(id) { return unwrap(await api.post(`/work-orders/${id}/technical-closure/submit`)); }
export async function aprobarCierreTecnico(id, comentario = null) { return unwrap(await api.post(`/work-orders/${id}/technical-closure/approve`, { comentario })); }
export async function devolverCierreTecnico(id, comentario) { return unwrap(await api.post(`/work-orders/${id}/technical-closure/return`, { comentario })); }
export async function reabrirCierreTecnico(id, motivo) { return unwrap(await api.post(`/work-orders/${id}/technical-closure/reopen`, { motivo })); }
export async function descargarCierreTecnicoPdf(id) { return (await api.get(`/work-orders/${id}/technical-closure/pdf`, { responseType: "blob" })).data; }
export async function obtenerCierreFinanciero(id) { return unwrap(await api.get(`/work-orders/${id}/financial-closure`)); }
export async function guardarCierreFinanciero(id, payload) { return unwrap(await api.put(`/work-orders/${id}/financial-closure`, payload)); }
export async function cerrarCierreFinanciero(id) { return unwrap(await api.post(`/work-orders/${id}/financial-closure/close`)); }
export async function reabrirCierreFinanciero(id, motivo) { return unwrap(await api.post(`/work-orders/${id}/financial-closure/reopen`, { motivo })); }
