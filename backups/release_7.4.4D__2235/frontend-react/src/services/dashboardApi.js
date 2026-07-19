import api, { getApiErrorMessage } from "../api/api";

export async function getDashboard() {
  try {
    const response = await api.get("/dashboard/kpis");
    return response.data;
  } catch (error) {
    throw new Error(
      getApiErrorMessage(error, "No fue posible actualizar los indicadores del panel."),
    );
  }
}
