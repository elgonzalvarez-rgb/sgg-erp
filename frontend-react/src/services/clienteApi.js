import api from '../api/api';
const unwrap=r=>r?.data?.data??r?.data;
export async function obtenerClientes(){return unwrap(await api.get('/clientes/'));}
export async function obtenerCliente(id){return unwrap(await api.get(`/clientes/${id}`));}
export async function crearCliente(data){return unwrap(await api.post('/clientes/',data));}
export async function actualizarCliente(id,data){return unwrap(await api.put(`/clientes/${id}`,data));}
export async function eliminarCliente(id){return unwrap(await api.delete(`/clientes/${id}`));}
