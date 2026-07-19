import { useState } from "react";

import {
Box,
Paper,
Typography,
Grid,
TextField,
Button,
MenuItem
} from "@mui/material";

import { crearOT } from "../../services/ordenTrabajoApi";

export default function NuevaOT() {

const [formulario,setFormulario]=useState({

cliente:"",
vehiculo:"",
patente:"",
kilometraje:"",
prioridad:"NORMAL",
descripcion:""

});

function cambiar(e){

setFormulario({

...formulario,

[e.target.name]:e.target.value

});

}

async function guardar(){

try{

await crearOT(formulario);

alert("Orden creada correctamente.");

}catch(error){

console.error(error);

alert("Error al guardar.");

}

}

return(

<Box>

<Typography
variant="h4"
fontWeight="bold"
mb={3}
>

Nueva Orden de Trabajo

</Typography>

<Paper sx={{p:4}}>

<Grid container spacing={3}>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

name="cliente"

label="Cliente"

fullWidth

value={formulario.cliente}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

name="vehiculo"

label="Vehículo"

fullWidth

value={formulario.vehiculo}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 4, }}>

<TextField

name="patente"

label="Patente"

fullWidth

value={formulario.patente}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 4, }}>

<TextField

name="kilometraje"

label="Kilometraje"

type="number"

fullWidth

value={formulario.kilometraje}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 4, }}>

<TextField

name="prioridad"

select

label="Prioridad"

fullWidth

value={formulario.prioridad}

onChange={cambiar}

>

<MenuItem value="NORMAL">

Normal

</MenuItem>

<MenuItem value="ALTA">

Alta

</MenuItem>

<MenuItem value="URGENTE">

Urgente

</MenuItem>

</TextField>

</Grid>

<Grid size={{ xs: 12, }}>

<TextField

name="descripcion"

label="Descripción"

multiline

rows={6}

fullWidth

value={formulario.descripcion}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, }}>

<Button

variant="contained"

size="large"

onClick={guardar}

>

Guardar Orden

</Button>

</Grid>

</Grid>

</Paper>

</Box>

);

}