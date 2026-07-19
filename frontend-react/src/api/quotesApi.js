import api from "./api";

function unwrap(response) {
  return response?.data?.data ?? response?.data;
}

export async function listarCotizaciones(params = {}) {
  const response = await api.get("/quotes/", { params });
  return unwrap(response);
}


export async function obtenerResumenCotizaciones() {
  const response = await api.get("/quotes/summary");
  return unwrap(response);
}

export async function obtenerCotizacion(id) {
  const response = await api.get(`/quotes/${id}`);
  return unwrap(response);
}

export async function obtenerHistorialCotizacion(id) {
  const response = await api.get(`/quotes/${id}/history`);
  return unwrap(response);
}

export async function crearCotizacion(payload) {
  const response = await api.post("/quotes/", payload);
  return unwrap(response);
}

export async function duplicarCotizacion(id) {
  const response = await api.post(`/quotes/${id}/duplicate`);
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

export async function descargarPdfCotizacion(id, numero = "cotizacion") {
  const response = await api.get(`/quotes/${id}/pdf`, {
    responseType: "blob",
  });

  const url = window.URL.createObjectURL(response.data);
  const link = document.createElement("a");

  link.href = url;
  link.download = `${numero}.pdf`;
  document.body.appendChild(link);
  link.click();
  link.remove();

  window.URL.revokeObjectURL(url);
}
