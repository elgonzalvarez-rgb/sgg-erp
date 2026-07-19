import api from '../api/api'; const unwrap=r=>r?.data?.data??r?.data;
export async function obtenerVehiculos(){return unwrap(await api.get('/vehiculos/'));}
export async function obtenerVehiculo(id){return unwrap(await api.get(`/vehiculos/${id}`));}
export async function crearVehiculo(data){return unwrap(await api.post('/vehiculos/',data));}
export async function actualizarVehiculo(id,data){return unwrap(await api.put(`/vehiculos/${id}`,data));}
export async function eliminarVehiculo(id){return unwrap(await api.delete(`/vehiculos/${id}`));}
export async function buscarPatente(v){return unwrap(await api.get(`/vehiculos/patente/${v}`));}
export async function buscarVehiculosCliente(id){return unwrap(await api.get(`/vehiculos/cliente/${id}`));}
