import api from "./api";

const unwrap = (response) => response?.data?.data ?? response?.data;

export async function listarReservasOT(orderId) {
  return unwrap(await api.get(`/inventory-integration/work-orders/${orderId}/reservations`));
}

export async function consultarDisponibilidad(partId) {
  return unwrap(await api.get(`/inventory-integration/parts/${partId}/availability`));
}

export async function reservarInventario(orderId, sparePartId, quantity) {
  return unwrap(await api.post(`/inventory-integration/work-orders/${orderId}/reservations`, {
    spare_part_id: sparePartId,
    quantity,
  }));
}

export async function liberarReserva(reservationId) {
  return unwrap(await api.post(`/inventory-integration/reservations/${reservationId}/release`));
}

export async function solicitarCompraFaltante(orderId, payload) {
  return unwrap(await api.post(`/inventory-integration/work-orders/${orderId}/shortage-request`, payload));
}
