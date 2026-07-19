import { useEffect, useState } from "react";

import {
    Box,
    Typography,
    CircularProgress
} from "@mui/material";

import { useNavigate,useParams } from "react-router-dom";

import InventarioForm from "../../components/inventario/InventarioForm";

import {

    obtenerRepuesto,

    actualizarRepuesto

} from "../../services/inventarioApi";

export default function EditarRepuesto(){

    const { id } = useParams();

    const navigate = useNavigate();

    const [repuesto,setRepuesto]=useState(null);

    useEffect(()=>{

        async function cargar(){

            const data=await obtenerRepuesto(id);

            setRepuesto(data);

        }

        cargar();

    },[id]);

    async function guardar(){

        await actualizarRepuesto(id,repuesto);

        navigate("/inventario");

    }

    if(!repuesto){

        return <CircularProgress/>;

    }

    return(

        <Box>

            <Typography

                variant="h4"

                mb={3}

            >

                Editar Repuesto

            </Typography>

            <InventarioForm

                repuesto={repuesto}

                setRepuesto={setRepuesto}

                guardar={guardar}

            />

        </Box>

    );

}