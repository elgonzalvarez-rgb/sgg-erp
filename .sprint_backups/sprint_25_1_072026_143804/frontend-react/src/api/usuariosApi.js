import api from "./api";

export async function listarUsuarios(params = {}) {
  const { data } = await api.get("/usuarios/", { params });
  return data;
}

export async function crearUsuario(payload) {
  const { data } = await api.post("/usuarios/", payload);
  return data;
}

export async function actualizarUsuario(id, payload) {
  const { data } = await api.put(`/usuarios/${id}`, payload);
  return data;
}

export async function cambiarEstadoUsuario(id, active) {
  const { data } = await api.patch(`/usuarios/${id}/status`, { active });
  return data;
}

export async function restablecerPassword(id, newPassword) {
  await api.post(`/usuarios/${id}/reset-password`, { new_password: newPassword });
}

export async function listarRoles() {
  const { data } = await api.get("/security/roles");
  return data;
}
