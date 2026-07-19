import { useState } from "react";

import {
    Box,
    Typography
} from "@mui/material";

import { useNavigate } from "react-router-dom";

import InventarioForm from "../../components/inventario/InventarioForm";

import {
    crearRepuesto
} from "../../services/inventarioApi";

export default function NuevoRepuesto(){

    const navigate = useNavigate();

    const [repuesto,setRepuesto]=useState({

        codigo:"",
        nombre:"",
        descripcion:"",
        marca:"",
        categoria:"",
        stock:0,
        stock_minimo:5,
        precio:0

    });

    async function guardar(){

        await crearRepuesto(repuesto);

        navigate("/inventario");

    }

    return(

        <Box>

            <Typography
                variant="h4"
                mb={3}
            >

                Nuevo Repuesto

            </Typography>

            <InventarioForm

                repuesto={repuesto}

                setRepuesto={setRepuesto}

                guardar={guardar}

            />

        </Box>

    );

}