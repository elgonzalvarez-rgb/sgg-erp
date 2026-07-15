import api from "./api";

function unwrap(response) {
  return response?.data?.data ?? response?.data;
}

export async function listarCotizaciones(params = {}) {
  const response = await api.get("/quotes/", { params });
  return unwrap(response);
}

export async function obtenerCotizacion(id) {
  const response = await api.get(`/quotes/${id}`);
  return unwrap(response);
}

export async function crearCotizacion(payload) {
  const response = await api.post("/quotes/", payload);
  return unwrap(response);
}

export async function actualizarCotizacion(id, payload) {
  const response = await api.put(`/quotes/${id}`, payload);
  return unwrap(response);
}

export async function enviarCotizacion(id) {
  const response = await api.post(`/quotes/${id}/send`);
  return unwrap(response);
}

export async function aprobarCotizacion(id) {
  const response = await api.post(`/quotes/${id}/approve`);
  return unwrap(response);
}

export async function rechazarCotizacion(id, motivo) {
  const response = await api.post(`/quotes/${id}/reject`, { motivo });
  return unwrap(response);
}
