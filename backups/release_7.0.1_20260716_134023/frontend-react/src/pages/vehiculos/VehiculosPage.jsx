import { useEffect, useState } from "react";

import {
    Box,
    Typography,
    Button
} from "@mui/material";

import AddIcon from "@mui/icons-material/Add";

import { useNavigate } from "react-router-dom";

import VehiculoTable from "../../components/vehiculos/VehiculoTable";
import FiltroVehiculos from "../../components/vehiculos/FiltroVehiculos";

import { obtenerVehiculos } from "../../services/vehiculoApi";

export default function VehiculosPage() {

    const navigate = useNavigate();

    const [vehiculos, setVehiculos] = useState([]);

    async function cargar() {

        const data = await obtenerVehiculos();

        setVehiculos(data);

    }

    useEffect(() => {

        cargar();

    }, []);

    return (

        <Box>

            <Typography
                variant="h4"
                fontWeight="bold"
                mb={3}
            >

                Vehículos

            </Typography>

            <FiltroVehiculos />

            <Button
                sx={{ mt: 2, mb: 3 }}
                variant="contained"
                startIcon={<AddIcon />}
                onClick={() => navigate("/vehiculos/nuevo")}
            >

                Nuevo Vehículo

            </Button>

            <VehiculoTable
                vehiculos={vehiculos}
                actualizar={cargar}
            />

        </Box>

    );

}