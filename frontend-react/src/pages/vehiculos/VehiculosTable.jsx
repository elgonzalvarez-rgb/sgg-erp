import {

Table,
TableHead,
TableRow,
TableCell,
TableBody,
IconButton,
Paper

} from "@mui/material";

import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";
import VisibilityIcon from "@mui/icons-material/Visibility";

import { useNavigate } from "react-router-dom";

import { eliminarVehiculo } from "../../services/vehiculoApi";

export default function VehiculoTable({

vehiculos,

actualizar

}){

const navigate=useNavigate();

async function eliminar(id){

if(!window.confirm("¿Eliminar vehículo?")) return;

await eliminarVehiculo(id);

actualizar();

}

return(

<Paper>

<Table>

<TableHead>

<TableRow>

<TableCell>Patente</TableCell>

<TableCell>Marca</TableCell>

<TableCell>Modelo</TableCell>

<TableCell>Año</TableCell>

<TableCell>KM</TableCell>

<TableCell align="center">

Acciones

</TableCell>

</TableRow>

</TableHead>

<TableBody>

{

vehiculos.map((v)=>(

<TableRow key={v.id}>

<TableCell>{v.patente}</TableCell>

<TableCell>{v.marca}</TableCell>

<TableCell>{v.modelo}</TableCell>

<TableCell>{v.anio}</TableCell>

<TableCell>{v.kilometraje}</TableCell>

<TableCell align="center">

<IconButton

onClick={()=>navigate(`/vehiculos/${v.id}`)}

>

<VisibilityIcon/>

</IconButton>

<IconButton

onClick={()=>navigate(`/vehiculos/editar/${v.id}`)}

>

<EditIcon/>

</IconButton>

<IconButton

color="error"

onClick={()=>eliminar(v.id)}

>

<DeleteIcon/>

</IconButton>

</TableCell>

</TableRow>

))

}

</TableBody>

</Table>

</Paper>

);

}