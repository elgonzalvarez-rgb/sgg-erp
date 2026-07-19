import api from "./api";

export async function obtenerEstadoReleaseCandidate() {
  const { data } = await api.get("/release-candidate/status");
  return data;
}
