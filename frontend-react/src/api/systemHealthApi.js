import api from "./api";

export async function obtenerSaludSistema() {
  const { data } = await api.get("/system-health/status");
  return data;
}

export async function obtenerPreparacionPro() {
  return (await api.get("/system-health/pro-readiness")).data;
}
