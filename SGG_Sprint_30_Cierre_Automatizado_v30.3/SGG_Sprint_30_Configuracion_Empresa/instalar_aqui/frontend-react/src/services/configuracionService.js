import api from "./api";

export const obtenerConfiguracionEmpresa = async () => {
  const { data } = await api.get("/configuracion/empresa");
  return data;
};

export const guardarConfiguracionEmpresa = async (payload) => {
  const { data } = await api.put("/configuracion/empresa", payload);
  return data;
};

export const listarSucursales = async () => {
  const { data } = await api.get("/configuracion/sucursales");
  return data;
};

export const crearSucursal = async (payload) => {
  const { data } = await api.post("/configuracion/sucursales", payload);
  return data;
};

export const actualizarSucursal = async (id, payload) => {
  const { data } = await api.put(`/configuracion/sucursales/${id}`, payload);
  return data;
};
