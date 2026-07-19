import {

Box,
Paper,
Typography,
Grid

} from "@mui/material";

export default function VehiculoDetalle(){

return(

<Box>

<Typography

variant="h4"

mb={3}

>

Ficha del Vehículo

</Typography>

<Paper sx={{p:4}}>

<Grid container spacing={3}>

<Grid size={{ xs: 6, }}>

<Typography>

Patente

</Typography>

</Grid>

<Grid size={{ xs: 6, }}>

<Typography>

Marca

</Typography>

</Grid>

<Grid size={{ xs: 6, }}>

<Typography>

Modelo

</Typography>

</Grid>

<Grid size={{ xs: 6, }}>

<Typography>

Kilometraje

</Typography>

</Grid>

<Grid size={{ xs: 12, }}>

<Typography>

Aquí aparecerá el historial completo del vehículo.

</Typography>

</Grid>

</Grid>

</Paper>

</Box>

);

}