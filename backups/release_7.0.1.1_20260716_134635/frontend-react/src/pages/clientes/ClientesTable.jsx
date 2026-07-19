import {

useEffect,
useState

} from "react";

import {

Paper,
Table,
TableHead,
TableBody,
TableCell,
TableRow,
TableContainer,
IconButton

} from "@mui/material";

import DeleteIcon from "@mui/icons-material/Delete";
import EditIcon from "@mui/icons-material/Edit";

import {

obtenerClientes,
eliminarCliente

} from "../../services/clienteApi";

export default function ClientesTable(){

const [clientes,setClientes]=useState([]);

async function cargar(){

const datos=await obtenerClientes();

setClientes(datos);

}

useEffect(()=>{

cargar();

},[]);

async function eliminar(id){

if(!window.confirm("Eliminar cliente?")) return;

await eliminarCliente(id);

cargar();

}

return(

<TableContainer component={Paper}>

<Table>

<TableHead>

<TableRow>

<TableCell>Nombre</TableCell>

<TableCell>Rut</TableCell>

<TableCell>Teléfono</TableCell>

<TableCell>Email</TableCell>

<TableCell align="center">

Acciones

</TableCell>

</TableRow>

</TableHead>

<TableBody>

{

clientes.map(cliente=>(

<TableRow key={cliente.id}>

<TableCell>

{cliente.nombre}

</TableCell>

<TableCell>

{cliente.rut}

</TableCell>

<TableCell>

{cliente.telefono}

</TableCell>

<TableCell>

{cliente.email}

</TableCell>

<TableCell align="center">

<IconButton>

<EditIcon/>

</IconButton>

<IconButton

color="error"

onClick={()=>eliminar(cliente.id)}

>

<DeleteIcon/>

</IconButton>

</TableCell>

</TableRow>

))

}

</TableBody>

</Table>

</TableContainer>

);

}