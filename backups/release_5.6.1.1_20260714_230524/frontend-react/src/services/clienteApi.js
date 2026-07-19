import axios from "axios";

const API = "http://127.0.0.1:8000/clientes";

export async function obtenerClientes(){

    const response=await axios.get(API);

    return response.data;

}

export async function obtenerCliente(id){

    const response=await axios.get(`${API}/${id}`);

    return response.data;

}

export async function crearCliente(data){

    const response=await axios.post(API,data);

    return response.data;

}

export async function actualizarCliente(id,data){

    const response=await axios.put(

        `${API}/${id}`,
        data

    );

    return response.data;

}

export async function eliminarCliente(id){

    await axios.delete(`${API}/${id}`);

}