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
// CERRAR OT - CON VALIDACIONES
// ===============================

/**
 * Cierra una OT con datos técnicos de cierre
 * @param {number} id - ID de la orden
 * @param {Object} datosClose - Datos del cierre
 * @param {string} datosClose.cierre_resultado - Resultado (Operativo/En Reparación/Pendiente/Devuelto)
 * @param {string} datosClose.cierre_trabajo_realizado - Trabajo realizado
 * @param {string} datosClose.cierre_recomendaciones - Recomendaciones
 * @param {string} datosClose.cierre_pendientes - Pendientes
 * @param {string} datosClose.cierre_recibido_por - Quién recibió
 * @returns {Promise<Object>} Respuesta del cierre
 */
export async function cerrarOT(id, datosClose){

    try {
        const response = await axios.post(
            `${API}/${id}/cerrar`,
            datosClose
        );
        return response.data;
    } catch (error) {
        // Re-lanzar error para manejo en componente
        throw error;
    }

}
