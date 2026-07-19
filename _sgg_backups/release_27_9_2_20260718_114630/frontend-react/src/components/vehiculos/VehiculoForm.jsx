import {

Grid,

TextField,

Button

} from "@mui/material";

export default function VehiculoForm({

vehiculo,

setVehiculo,

guardar

}){

function cambiar(e){

setVehiculo({

...vehiculo,

[e.target.name]:e.target.value

});

}

return(

<Grid container spacing={2}>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

fullWidth

name="patente"

label="Patente"

value={vehiculo.patente}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

fullWidth

name="marca"

label="Marca"

value={vehiculo.marca}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

fullWidth

name="modelo"

label="Modelo"

value={vehiculo.modelo}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

fullWidth

name="anio"

label="Año"

value={vehiculo.anio}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, }}>

<TextField

fullWidth

name="kilometraje"

label="Kilometraje"

value={vehiculo.kilometraje}

onChange={cambiar}

/>

</Grid>

<Grid size={{ xs: 12, }}>

<Button

variant="contained"

onClick={guardar}

>

Guardar

</Button>

</Grid>

</Grid>

)

}