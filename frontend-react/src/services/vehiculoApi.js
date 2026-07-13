import axios from "axios";

const API = "http://127.0.0.1:8000/vehiculos";

// ===============================
// LISTAR
// ===============================

export async function obtenerVehiculos() {

    const response = await axios.get(API);

    return response.data;

}

// ===============================
// OBTENER UNO
// ===============================

export async function obtenerVehiculo(id) {

    const response = await axios.get(`${API}/${id}`);

    return response.data;

}

// ===============================
// CREAR
// ===============================

export async function crearVehiculo(data) {

    const response = await axios.post(API, data);

    return response.data;

}

// ===============================
// ACTUALIZAR
// ===============================

export async function actualizarVehiculo(id, data) {

    const response = await axios.put(`${API}/${id}`, data);

    return response.data;

}

// ===============================
// ELIMINAR
// ===============================

export async function eliminarVehiculo(id) {

    await axios.delete(`${API}/${id}`);

}

// ===============================
// BUSCAR POR PATENTE
// ===============================

export async function buscarPatente(patente) {

    const response = await axios.get(`${API}/patente/${patente}`);

    return response.data;

}

// ===============================
// BUSCAR POR CLIENTE
// ===============================

export async function buscarVehiculosCliente(clienteId) {

    const response = await axios.get(`${API}/cliente/${clienteId}`);

    return response.data;

}