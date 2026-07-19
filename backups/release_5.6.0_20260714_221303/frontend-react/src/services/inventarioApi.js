import axios from "axios";

const API = "http://127.0.0.1:8000/repuestos";

export async function obtenerRepuestos() {

    const response = await axios.get(API);

    return response.data;

}

export async function obtenerRepuesto(id) {

    const response = await axios.get(`${API}/${id}`);

    return response.data;

}

export async function crearRepuesto(data) {

    const response = await axios.post(API, data);

    return response.data;

}

export async function actualizarRepuesto(id, data) {

    const response = await axios.put(`${API}/${id}`, data);

    return response.data;

}

export async function eliminarRepuesto(id) {

    await axios.delete(`${API}/${id}`);

}

export async function obtenerStockBajo() {

    const response = await axios.get(`${API}/stock/bajo`);

    return response.data;

}