import api from "./api";
export async function loadSchedulingState(){ const {data}=await api.get("/scheduling/state"); return data; }
export async function saveSchedulingState(state){ const {data}=await api.put("/scheduling/state",state); return data; }
export async function getSchedulingCapacity(params={}){ const {data}=await api.get("/scheduling/capacity",{params}); return data; }
export async function getSchedulingHistory(id){ const {data}=await api.get(`/scheduling/events/${id}/history`); return data; }
