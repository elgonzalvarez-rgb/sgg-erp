import { useState } from "react";

import {

Box,

Typography

} from "@mui/material";

import { useNavigate } from "react-router-dom";

import VehiculoForm from "../../components/vehiculos/VehiculoForm";

import { crearVehiculo } from "../../services/vehiculoApi";

export default function NuevoVehiculo(){

const navigate=useNavigate();

const [vehiculo,setVehiculo]=useState({

patente:"",

marca:"",

modelo:"",

anio:"",

kilometraje:0

});

async function guardar(){

await crearVehiculo(vehiculo);

navigate("/vehiculos");

}

return(

<Box>

<Typography
variant="h4"
mb={3}
>

Nuevo Vehículo

</Typography>

<VehiculoForm

vehiculo={vehiculo}

setVehiculo={setVehiculo}

guardar={guardar}

/>

</Box>

)

}