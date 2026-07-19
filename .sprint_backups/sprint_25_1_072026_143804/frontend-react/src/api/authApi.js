import api from "./api";

export async function iniciarSesion(credenciales) {
  const { data } = await api.post("/auth/login", credenciales);
  return data;
}

export async function obtenerUsuarioActual() {
  const { data } = await api.get("/auth/me");
  return data;
}
