import { useEffect, useState } from "react";

import {
    Box,
    Typography,
    CircularProgress
} from "@mui/material";

import { useNavigate, useParams } from "react-router-dom";

import VehiculoForm from "../../components/vehiculos/VehiculoForm";

import {
    obtenerVehiculo,
    actualizarVehiculo
} from "../../services/vehiculoApi";

export default function EditarVehiculo(){

    const { id } = useParams();

    const navigate = useNavigate();

    const [vehiculo,setVehiculo]=useState(null);

    useEffect(()=>{

        async function cargar(){

            const data=await obtenerVehiculo(id);

            setVehiculo(data);

        }

        cargar();

    },[id]);

    async function guardar(){

        await actualizarVehiculo(id,vehiculo);

        navigate("/vehiculos");

    }

    if(!vehiculo){

        return <CircularProgress/>;

    }

    return(

        <Box>

            <Typography
                variant="h4"
                mb={3}
            >

                Editar Vehículo

            </Typography>

            <VehiculoForm

                vehiculo={vehiculo}

                setVehiculo={setVehiculo}

                guardar={guardar}

            />

        </Box>

    );

}