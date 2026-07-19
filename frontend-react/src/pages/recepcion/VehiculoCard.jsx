import {
Card,
CardContent,
Typography,
Grid,
TextField,
MenuItem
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

Vehículo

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

<Grid size={{ xs: 12, md: 6, }}>

<TextField
label="Año"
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
select
label="Combustible"
fullWidth
defaultValue="Diesel"
>

<MenuItem value="Diesel">

Diesel

</MenuItem>

<MenuItem value="Gasolina">

Gasolina

</MenuItem>

</TextField>

</Grid>

</Grid>

</CardContent>

</Card>

);

}