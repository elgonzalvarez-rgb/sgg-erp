import api from "./api";

export const obtenerVehiculos = () =>
    api.get("/vehiculos/");

export const crearVehiculo = (data) =>
    api.post("/vehiculos/", data);

export const actualizarVehiculo = (id, data) =>
    api.put(`/vehiculos/${id}`, data);

export const eliminarVehiculo = (id) =>
    api.delete(`/vehiculos/${id}`);