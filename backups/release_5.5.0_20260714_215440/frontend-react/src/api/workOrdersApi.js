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
