import api from "./api";

export async function getWorkshopSummary() {
  const { data } = await api.get("/workshop-control/summary");
  return data;
}

export async function getWorkshopBoard() {
  const { data } = await api.get("/workshop-control/board");
  return data;
}

export async function getAvailableMechanics() {
  const { data } = await api.get("/workshop-control/available-mechanics");
  return data;
}

export async function rescheduleWorkshopEvent(id, payload) {
  const { data } = await api.post(
    `/workshop-control/events/${id}/reschedule`,
    payload,
  );
  return data;
}
