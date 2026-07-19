import { useEffect, useState } from "react";

import {

Box,
Button,
Typography

} from "@mui/material";

import AddIcon from "@mui/icons-material/Add";

import ClienteTable from "../components/clientes/ClienteTable";

import ClienteDialog from "../components/clientes/ClienteDialog";

import {

obtenerClientes,
crearCliente,
actualizarCliente,
eliminarCliente

} from "../api/clientesApi";

export default function Clientes(){

const [clientes,setClientes]=useState([]);

const [open,setOpen]=useState(false);

const [clienteEditar,setClienteEditar]=useState(null);

const cargarClientes=async()=>{

try{

const data=await obtenerClientes();

setClientes(data);

}catch(error){

console.error(error);

}

};

useEffect(()=>{

cargarClientes();

},[]);

const nuevoCliente=()=>{

setClienteEditar(null);

setOpen(true);

};

const editarCliente=(cliente)=>{

setClienteEditar(cliente);

setOpen(true);

};

const guardarCliente=async(form)=>{

try{

if(clienteEditar){

await actualizarCliente(clienteEditar.id,form);

}else{

await crearCliente(form);

}

setOpen(false);

cargarClientes();

}catch(error){

console.error(error);

}

};

const borrarCliente=async(id)=>{

if(window.confirm("¿Eliminar cliente?")){

await eliminarCliente(id);

cargarClientes();

}

};

return(

<Box>

<Box

display="flex"

mb={3}

 sx={{ justifyContent: "space-between", alignItems: "center", }}>

<Typography

variant="h4"

fontWeight="bold"

>

Clientes

</Typography>

<Button

variant="contained"

startIcon={<AddIcon/>}

onClick={nuevoCliente}

>

Nuevo Cliente

</Button>

</Box>

<ClienteTable

clientes={clientes}

onEditar={editarCliente}

onEliminar={borrarCliente}

/>

<ClienteDialog

open={open}

onClose={()=>setOpen(false)}

cliente={clienteEditar}

guardar={guardarCliente}

/>

</Box>

);

}