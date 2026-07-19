import {

Card,
CardContent,
Typography,
Grid,
TextField

} from "@mui/material";

export default function VehiculoCard(){

return(

<Card>

<CardContent>

<Typography
variant="h6"
fontWeight="bold"
mb={3}
>

Datos del Vehículo

</Typography>

<Grid container spacing={2}>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Patente"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Kilometraje"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Marca"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Modelo"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, }}>

<TextField

label="Observaciones"

multiline

rows={4}

fullWidth

/>

</Grid>

</Grid>

</CardContent>

</Card>

);

}