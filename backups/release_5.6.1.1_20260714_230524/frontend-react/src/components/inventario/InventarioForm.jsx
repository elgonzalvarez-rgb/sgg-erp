import {
    Paper,
    Grid,
    TextField,
    Button
} from "@mui/material";

import { useState } from "react";

export default function InventarioForm({

    onGuardar

}){

    const [formulario,setFormulario]=useState({

        codigo:"",
        nombre:"",
        stock:0,
        stock_minimo:0

    });

    function cambiar(e){

        setFormulario({

            ...formulario,

            [e.target.name]:e.target.value

        });

    }

    function guardar(){

        if(onGuardar){

            onGuardar(formulario);

        }

    }

    return(

        <Paper sx={{p:3}}>

            <Grid container spacing={2}>

                <Grid item xs={12} md={6}>

                    <TextField

                        fullWidth

                        label="Código"

                        name="codigo"

                        value={formulario.codigo}

                        onChange={cambiar}

                    />

                </Grid>

                <Grid item xs={12} md={6}>

                    <TextField

                        fullWidth

                        label="Nombre"

                        name="nombre"

                        value={formulario.nombre}

                        onChange={cambiar}

                    />

                </Grid>

                <Grid item xs={12} md={6}>

                    <TextField

                        fullWidth

                        type="number"

                        label="Stock"

                        name="stock"

                        value={formulario.stock}

                        onChange={cambiar}

                    />

                </Grid>

                <Grid item xs={12} md={6}>

                    <TextField

                        fullWidth

                        type="number"

                        label="Stock mínimo"

                        name="stock_minimo"

                        value={formulario.stock_minimo}

                        onChange={cambiar}

                    />

                </Grid>

                <Grid item xs={12}>

                    <Button

                        variant="contained"

                        onClick={guardar}

                    >

                        Guardar Repuesto

                    </Button>

                </Grid>

            </Grid>

        </Paper>

    );

}