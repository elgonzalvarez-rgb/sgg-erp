import { useEffect, useState } from "react";

import {
    Box,
    Typography,
    Button
} from "@mui/material";

import AddIcon from "@mui/icons-material/Add";

import { useNavigate } from "react-router-dom";

import InventarioTable from "../../components/inventario/InventarioTable";
import FiltroInventario from "../../components/inventario/FiltroInventario";
import StockCard from "../../components/inventario/StockCard";

import {
    obtenerRepuestos,
    obtenerStockBajo
} from "../../services/inventarioApi";

export default function InventarioPage() {

    const navigate = useNavigate();

    const [repuestos, setRepuestos] = useState([]);
    const [stockBajo, setStockBajo] = useState([]);

    async function cargar() {

        const lista = await obtenerRepuestos();

        setRepuestos(lista);

        const stock = await obtenerStockBajo();

        setStockBajo(stock);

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

                Inventario

            </Typography>

            <StockCard stock={stockBajo.length} />

            <FiltroInventario />

            <Button
                sx={{ mt: 3, mb: 3 }}
                variant="contained"
                startIcon={<AddIcon />}
                onClick={() => navigate("/inventario/nuevo")}
            >

                Nuevo Repuesto

            </Button>

            <InventarioTable

                repuestos={repuestos}

                actualizar={cargar}

            />

        </Box>

    );

}