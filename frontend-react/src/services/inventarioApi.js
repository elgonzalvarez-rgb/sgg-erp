import api from "../api/api";

function unwrap(response) { return response?.data?.data ?? response?.data; }
export async function obtenerRepuestos(params = {}) { return unwrap(await api.get("/repuestos/", { params })); }
export async function obtenerRepuesto(id) { return unwrap(await api.get(`/repuestos/${id}`)); }
export async function crearRepuesto(data) { return unwrap(await api.post("/repuestos/", data)); }
export async function actualizarRepuesto(id, data) { return unwrap(await api.put(`/repuestos/${id}`, data)); }
export async function eliminarRepuesto(id) { return unwrap(await api.delete(`/repuestos/${id}`)); }
export async function obtenerStockBajo() { return unwrap(await api.get("/repuestos/stock/bajo")); }
export async function obtenerResumenInventario() { return unwrap(await api.get("/repuestos/resumen")); }
export async function registrarMovimiento(id, payload) { return unwrap(await api.post(`/repuestos/${id}/movimientos`, payload)); }
export async function obtenerKardex(id) { return unwrap(await api.get(`/repuestos/${id}/kardex`)); }
