import api from "./api";

const unwrap = (response) => response?.data?.data ?? response?.data;

export async function getIntegratedOperationsSummary() {
  return unwrap(await api.get("/integrated-operations/summary"));
}

export async function getIntegratedWorkOrders() {
  return unwrap(await api.get("/integrated-operations/work-orders"));
}

export async function getInventoryAlerts() {
  return unwrap(await api.get("/integrated-operations/inventory/alerts"));
}

export async function getOpenPurchases() {
  return unwrap(await api.get("/integrated-operations/purchasing/open"));
}
