import api from "./api";

export const obtenerOrdenes = async () => {

    const response = await api.get("/ordenes");

    return response.data;

};

export const crearOrden = async (orden) => {

    const response = await api.post("/ordenes", orden);

    return response.data;

};

export const actualizarOrden = async (id, orden) => {

    const response = await api.put(`/ordenes/${id}`, orden);

    return response.data;

};

export const eliminarOrden = async (id) => {

    const response = await api.delete(`/ordenes/${id}`);

    return response.data;

};