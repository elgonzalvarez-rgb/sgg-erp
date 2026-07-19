import api from "./api";

export async function listarRecepciones(params = {}) {
  const { data } = await api.get("/receptions/", { params });
  return Array.isArray(data) ? data : [];
}

export async function obtenerRecepcion(id) {
  const { data } = await api.get(`/receptions/${id}`);
  return data;
}

export async function crearRecepcion(payload) {
  const { data } = await api.post("/receptions/", payload);
  return data;
}

export async function generarOrdenTrabajo(id) {
  const { data } = await api.post(`/receptions/${id}/generate-work-order`);
  return data;
}

export async function cancelarRecepcion(id, motivo) {
  const { data } = await api.post(`/receptions/${id}/cancel`, { motivo });
  return data;
}

export async function listarClientes() {
  const { data } = await api.get("/clientes/");
  return Array.isArray(data) ? data : [];
}

export async function listarVehiculos() {
  const { data } = await api.get("/vehiculos/");
  return Array.isArray(data) ? data : [];
}
