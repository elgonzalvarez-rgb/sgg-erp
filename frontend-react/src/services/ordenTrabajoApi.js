import axios from "axios";

const API = "http://127.0.0.1:8000/ordenes-trabajo";

// ===============================
// LISTAR
// ===============================

export async function obtenerOT() {

    const response = await axios.get(API);

    return response.data;

}

// ===============================
// OBTENER POR ID
// ===============================

export async function obtenerOTPorId(id) {

    const response = await axios.get(

        `${API}/${id}`

    );

    return response.data;

}

// ===============================
// CREAR
// ===============================

export async function crearOT(data) {

    const response = await axios.post(

        API,
        data

    );

    return response.data;

}

// ===============================
// ACTUALIZAR
// ===============================

export async function actualizarOT(id,data){

    const response=await axios.put(

        `${API}/${id}`,
        data

    );

    return response.data;

}

// ===============================
// ELIMINAR
// ===============================

export async function eliminarOT(id){

    await axios.delete(

        `${API}/${id}`

    );

}

// ===============================
// CERRAR OT
// ===============================

export async function cerrarOT(id){

    const response=await axios.post(

        `${API}/${id}/cerrar`

    );

    return response.data;

}