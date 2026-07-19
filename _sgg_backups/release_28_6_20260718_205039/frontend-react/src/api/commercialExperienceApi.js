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
