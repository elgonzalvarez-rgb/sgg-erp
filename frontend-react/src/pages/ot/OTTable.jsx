import {

Paper,
Typography,
Button

} from "@mui/material";

import {

DataGrid

} from "@mui/x-data-grid";

export default function OTTable({

rows,

onNueva

}){

const columns=[

{

field:"numero_ot",

headerName:"OT",

width:130

},

{

field:"estado",

headerName:"Estado",

width:170

},

{

field:"descripcion",

headerName:"Descripción",

flex:1

},

{

field:"prioridad",

headerName:"Prioridad",

width:150

},

{

field:"fecha_ingreso",

headerName:"Ingreso",

width:180

}

];

return(

<Paper sx={{p:3}}>

<Typography

variant="h5"

fontWeight="bold"

mb={3}

>

Órdenes de Trabajo

</Typography>

<Button

variant="contained"

onClick={onNueva}

sx={{mb:3}}

>

Nueva Orden

</Button>

<div style={{height:650}}>

<DataGrid

rows={rows}

columns={columns}

pageSizeOptions={[10,25,50]}

/>

</div>

</Paper>

);

}