import api, { getApiErrorMessage } from "../api/api";

export async function getRecentActivity({ limit = 12, offset = 0 } = {}) {
  try {
    const response = await api.get("/activity/recent", {
      params: { limit, offset },
    });
    return response.data;
  } catch (error) {
    throw new Error(
      getApiErrorMessage(error, "No fue posible cargar la actividad del taller."),
    );
  }
}

export async function getActivitySummary() {
  try {
    const response = await api.get("/activity/summary");
    return response.data;
  } catch (error) {
    throw new Error(
      getApiErrorMessage(error, "No fue posible cargar el resumen de actividad."),
    );
  }
}
