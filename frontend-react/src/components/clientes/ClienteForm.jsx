import {

Grid,

TextField,

Button

} from "@mui/material";

import {

useState,

useEffect

} from "react";

export default function ClienteForm({

cliente,

guardar

}){

const [form,setForm]=useState({

nombre:"",

telefono:"",

email:"",

direccion:""

});

useEffect(()=>{

if(cliente){

setForm(cliente);

}

},[cliente]);

const cambiar=(e)=>{

setForm({

...form,

[e.target.name]:e.target.value

});

};

return(

<Grid

container

spacing={2}

mt={1}

>

<Grid size={12}>

<TextField

label="Nombre"

name="nombre"

fullWidth

value={form.nombre}

onChange={cambiar}

/>

</Grid>

<Grid size={6}>

<TextField

label="Teléfono"

name="telefono"

fullWidth

value={form.telefono}

onChange={cambiar}

/>

</Grid>

<Grid size={6}>

<TextField

label="Correo"

name="email"

fullWidth

value={form.email}

onChange={cambiar}

/>

</Grid>

<Grid size={12}>

<TextField

label="Dirección"

name="direccion"

fullWidth

value={form.direccion}

onChange={cambiar}

/>

</Grid>

<Grid size={12}>

<Button

variant="contained"

fullWidth

onClick={()=>guardar(form)}

>

Guardar Cliente

</Button>

</Grid>

</Grid>

);

}