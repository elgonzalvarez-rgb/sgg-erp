import api from "./api";

export const obtenerEquipos = async () => {

    const response = await api.get("/vehiculos");

    return response.data;

};

export const crearEquipo = async (equipo) => {

    const response = await api.post("/vehiculos", equipo);

    return response.data;

};

export const actualizarEquipo = async (id, equipo) => {

    const response = await api.put(`/vehiculos/${id}`, equipo);

    return response.data;

};

export const eliminarEquipo = async (id) => {

    const response = await api.delete(`/vehiculos/${id}`);

    return response.data;

};