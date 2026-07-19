import api from "./api";

export const obtenerInventario = async () => {

    const response = await api.get("/inventario");

    return response.data;

};

export const crearItem = async (item) => {

    const response = await api.post("/inventario", item);

    return response.data;

};

export const actualizarItem = async (id, item) => {

    const response = await api.put(`/inventario/${id}`, item);

    return response.data;

};

export const eliminarItem = async (id) => {

    const response = await api.delete(`/inventario/${id}`);

    return response.data;

};