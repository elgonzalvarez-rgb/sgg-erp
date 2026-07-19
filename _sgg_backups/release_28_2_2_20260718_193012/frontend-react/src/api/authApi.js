import api from "./api";

export async function iniciarSesion(credenciales) {
  const { data } = await api.post("/auth/login", credenciales);
  return data;
}

export async function obtenerUsuarioActual() {
  const { data } = await api.get("/auth/me");
  return data;
}

export async function renovarSesion() { const { data } = await api.post("/auth/refresh"); return data; }
export async function cerrarSesionServidor() { await api.post("/auth/logout"); }
export async function cerrarTodasLasSesiones() { await api.post("/auth/logout-all"); }
