import {

Table,
TableHead,
TableRow,
TableCell,
TableBody,
Paper,
IconButton

} from "@mui/material";

import EditIcon from "@mui/icons-material/Edit";
import DeleteIcon from "@mui/icons-material/Delete";

import { useNavigate } from "react-router-dom";

import { eliminarRepuesto } from "../../services/inventarioApi";

export default function InventarioTable({

repuestos,

actualizar

}){

const navigate = useNavigate();

async function eliminar(id){

if(!window.confirm("¿Eliminar repuesto?")) return;

await eliminarRepuesto(id);

actualizar();

}

return(

<Paper>

<Table>

<TableHead>

<TableRow>

<TableCell>Código</TableCell>

<TableCell>Nombre</TableCell>

<TableCell>Stock</TableCell>

<TableCell>Precio</TableCell>

<TableCell align="center">

Acciones

</TableCell>

</TableRow>

</TableHead>

<TableBody>

{

repuestos.map((r)=>(

<TableRow key={r.id}>

<TableCell>{r.codigo}</TableCell>

<TableCell>{r.nombre}</TableCell>

<TableCell>{r.stock}</TableCell>

<TableCell>{r.precio}</TableCell>

<TableCell align="center">

<IconButton

onClick={()=>navigate(`/inventario/editar/${r.id}`)}

>

<EditIcon/>

</IconButton>

<IconButton

color="error"

onClick={()=>eliminar(r.id)}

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

)

}