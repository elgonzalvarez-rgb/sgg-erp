import api from "../api/api";

function unwrap(response) {
  return response?.data?.data ?? response?.data;
}

export async function listarProveedores(params = {}) {
  const response = await api.get("/purchasing/suppliers", {
    params,
  });
  return unwrap(response);
}

export async function crearProveedor(payload) {
  const response = await api.post(
    "/purchasing/suppliers",
    payload,
  );
  return unwrap(response);
}

export async function actualizarProveedor(id, payload) {
  const response = await api.put(
    `/purchasing/suppliers/${id}`,
    payload,
  );
  return unwrap(response);
}

export async function desactivarProveedor(id) {
  const response = await api.delete(
    `/purchasing/suppliers/${id}`,
  );
  return unwrap(response);
}

export async function obtenerCatalogoProveedor(id) {
  const response = await api.get(
    `/purchasing/suppliers/${id}/catalog`,
  );
  return unwrap(response);
}

export async function guardarCatalogoProveedor(id, payload) {
  const response = await api.post(
    `/purchasing/suppliers/${id}/catalog`,
    payload,
  );
  return unwrap(response);
}

export async function eliminarCatalogoProveedor(
  supplierId,
  itemId,
) {
  const response = await api.delete(
    `/purchasing/suppliers/${supplierId}/catalog/${itemId}`,
  );
  return unwrap(response);
}


export async function listarOrdenesCompra(params = {}) {
  const response = await api.get(
    "/purchasing/purchase-orders",
    { params },
  );
  return unwrap(response);
}

export async function obtenerOrdenCompra(id) {
  const response = await api.get(
    `/purchasing/purchase-orders/${id}`,
  );
  return unwrap(response);
}

export async function crearOrdenCompra(payload) {
  const response = await api.post(
    "/purchasing/purchase-orders",
    payload,
  );
  return unwrap(response);
}

export async function actualizarOrdenCompra(id, payload) {
  const response = await api.put(
    `/purchasing/purchase-orders/${id}`,
    payload,
  );
  return unwrap(response);
}

export async function enviarOrdenCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-orders/${id}/send`,
  );
  return unwrap(response);
}

export async function aprobarOrdenCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-orders/${id}/approve`,
  );
  return unwrap(response);
}

export async function anularOrdenCompra(id) {
  const response = await api.post(
    `/purchasing/purchase-orders/${id}/cancel`,
  );
  return unwrap(response);
}


export async function listarRecepcionesCompra(orderId) {
  const response = await api.get(
    `/purchasing/purchase-orders/${orderId}/receipts`,
  );
  return unwrap(response);
}

export async function recibirOrdenCompra(
  orderId,
  payload,
) {
  const response = await api.post(
    `/purchasing/purchase-orders/${orderId}/receipts`,
    payload,
  );
  return unwrap(response);
}
