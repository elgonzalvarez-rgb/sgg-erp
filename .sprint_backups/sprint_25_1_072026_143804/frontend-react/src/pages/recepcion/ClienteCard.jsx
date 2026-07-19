import {
Card,
CardContent,
Typography,
Grid,
TextField
} from "@mui/material";

export default function ClienteCard(){

return(

<Card>

<CardContent>

<Typography
variant="h6"
mb={3}
>

Datos del Cliente

</Typography>

<Grid container spacing={2}>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="RUT"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Nombre"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Teléfono"

fullWidth

/>

</Grid>

<Grid size={{ xs: 12, md: 6, }}>

<TextField

label="Correo"

fullWidth

/>

</Grid>

</Grid>

</CardContent>

</Card>

)

}