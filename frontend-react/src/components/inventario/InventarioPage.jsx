import {

    Box,
    Typography

} from "@mui/material";

import {

    useEffect,
    useState

} from "react";

import StockCard from "../../components/inventario/StockCard";
import FiltroStock from "../../components/inventario/FiltroStock";
import MovimientoTable from "../../components/inventario/MovimientoTable";

import {

    obtenerRepuestos

} from "../../services/repuestosApi";

export default function InventarioPage(){

    const [stock,setStock]=useState([]);

    const [filtro,setFiltro]=useState("");

    useEffect(()=>{

        cargar();

    },[]);

    async function cargar(){

        try{

            const datos=await obtenerRepuestos();

            setStock(datos);

        }

        catch(error){

            console.error(error);

        }

    }

    const datos=stock.filter(item=>

        item.nombre
        ?.toLowerCase()
        .includes(filtro.toLowerCase())

    );

    return(

        <Box>

            <Typography

                variant="h4"

                fontWeight="bold"

                mb={4}

            >

                Inventario

            </Typography>

            <StockCard stock={stock}/>

            <Box mt={3}>

                <FiltroStock

                    filtro={filtro}

                    setFiltro={setFiltro}

                />

            </Box>

            <MovimientoTable

                datos={datos}

            />

        </Box>

    );

}