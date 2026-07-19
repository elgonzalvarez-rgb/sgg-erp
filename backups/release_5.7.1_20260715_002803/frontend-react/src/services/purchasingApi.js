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
