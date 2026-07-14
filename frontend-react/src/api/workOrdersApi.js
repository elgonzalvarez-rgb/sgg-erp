import api from "./api";

export async function listarOrdenesTrabajo(params = {}) {
  const response = await api.get("/work-orders/", { params });
  return response.data;
}

export async function obtenerOrdenTrabajo(id) {
  const response = await api.get(`/work-orders/${id}`);
  return response.data;
}

export async function listarMecanicos() {
  const response = await api.get("/work-orders/mechanics");
  return response.data;
}

export async function asignarMecanico(id, payload) {
  const response = await api.patch(`/work-orders/${id}/mechanic`, payload);
  return response.data;
}

export async function cambiarEstadoOrden(id, payload) {
  const response = await api.patch(`/work-orders/${id}/status`, payload);
  return response.data;
}

export async function actualizarDiagnostico(id, payload) {
  const response = await api.patch(`/work-orders/${id}/diagnosis`, payload);
  return response.data;
}

export async function agregarManoObra(id, payload) {
  const response = await api.post(`/work-orders/${id}/labor`, payload);
  return response.data;
}

export async function eliminarManoObra(id, itemId) {
  const response = await api.delete(`/work-orders/${id}/labor/${itemId}`);
  return response.data;
}

export async function agregarRepuesto(id, payload) {
  const response = await api.post(`/work-orders/${id}/parts`, payload);
  return response.data;
}

export async function eliminarRepuesto(id, itemId) {
  const response = await api.delete(`/work-orders/${id}/parts/${itemId}`);
  return response.data;
}

export async function actualizarDescuento(id, descuento) {
  const response = await api.patch(`/work-orders/${id}/discount`, { descuento });
  return response.data;
}
