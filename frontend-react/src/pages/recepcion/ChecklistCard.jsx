import {

Card,
CardContent,
Typography,
FormGroup,
FormControlLabel,
Checkbox,
Grid

} from "@mui/material";

export default function ChecklistCard(){

const items=[

"Luces",
"Frenos",
"Neumáticos",
"Batería",
"Aceite",
"Refrigerante",
"Limpiaparabrisas",
"Documentación"

];

return(

<Card>

<CardContent>

<Typography
variant="h6"
fontWeight="bold"
mb={2}
>

Checklist de Recepción

</Typography>

<FormGroup>

<Grid container>

{

items.map(item=>(

<Grid
key={item}
 size={{ xs: 12, md: 6, }}>

<FormControlLabel

control={<Checkbox/>}

label={item}

/>

</Grid>

))

}

</Grid>

</FormGroup>

</CardContent>

</Card>

);

}