import {useState} from "react";

import {

Grid,
TextField,
Button

} from "@mui/material";

import {

crearCliente

} from "../../services/clienteApi";

export default function ClienteForm(){

const [cliente,setCliente]=useState({

nombre:"",
rut:"",
telefono:"",
email:"",
direccion:""

});

function cambiar(e){

setCliente({

...cliente,

[e.target.name]:e.target.value

});

}

async function guardar(){

await crearCliente(cliente);

alert("Cliente registrado");

setCliente({

nombre:"",
rut:"",
telefono:"",
email:"",
direccion:""

});

}

return(

<Grid container spacing={3}>

<Grid item xs={6}>

<TextField

fullWidth

label="Nombre"

name="nombre"

value={cliente.nombre}

onChange={cambiar}

/>

</Grid>

<Grid item xs={6}>

<TextField

fullWidth

label="Rut"

name="rut"

value={cliente.rut}

onChange={cambiar}

/>

</Grid>

<Grid item xs={6}>

<TextField

fullWidth

label="Teléfono"

name="telefono"

value={cliente.telefono}

onChange={cambiar}

/>

</Grid>

<Grid item xs={6}>

<TextField

fullWidth

label="Correo"

name="email"

value={cliente.email}

onChange={cambiar}

/>

</Grid>

<Grid item xs={12}>

<TextField

fullWidth

label="Dirección"

name="direccion"

value={cliente.direccion}

onChange={cambiar}

/>

</Grid>

<Grid item xs={12}>

<Button

variant="contained"

onClick={guardar}

>

Guardar Cliente

</Button>

</Grid>

</Grid>

);

}