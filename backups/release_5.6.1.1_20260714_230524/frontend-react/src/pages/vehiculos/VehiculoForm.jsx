import {

    useState

} from "react";

import {

    Grid,
    TextField,
    Button

} from "@mui/material";

import {

    crearVehiculo

} from "../../services/vehiculoApi";

export default function VehiculoForm(){

    const [vehiculo,setVehiculo]=useState({

        patente:"",
        marca:"",
        modelo:"",
        anio:"",
        kilometraje:""

    });

    function cambiar(e){

        setVehiculo({

            ...vehiculo,

            [e.target.name]:e.target.value

        });

    }

    async function guardar(){

        await crearVehiculo(vehiculo);

        alert("Vehículo registrado.");

        setVehiculo({

            patente:"",
            marca:"",
            modelo:"",
            anio:"",
            kilometraje:""

        });

    }

    return(

        <Grid container spacing={3}>

            <Grid item xs={6}>

                <TextField

                    fullWidth

                    label="Patente"

                    name="patente"

                    value={vehiculo.patente}

                    onChange={cambiar}

                />

            </Grid>

            <Grid item xs={6}>

                <TextField

                    fullWidth

                    label="Marca"

                    name="marca"

                    value={vehiculo.marca}

                    onChange={cambiar}

                />

            </Grid>

            <Grid item xs={6}>

                <TextField

                    fullWidth

                    label="Modelo"

                    name="modelo"

                    value={vehiculo.modelo}

                    onChange={cambiar}

                />

            </Grid>

            <Grid item xs={3}>

                <TextField

                    fullWidth

                    label="Año"

                    name="anio"

                    value={vehiculo.anio}

                    onChange={cambiar}

                />

            </Grid>

            <Grid item xs={3}>

                <TextField

                    fullWidth

                    label="Kilometraje"

                    name="kilometraje"

                    value={vehiculo.kilometraje}

                    onChange={cambiar}

                />

            </Grid>

            <Grid item xs={12}>

                <Button

                    variant="contained"

                    onClick={guardar}

                >

                    Guardar Vehículo

                </Button>

            </Grid>

        </Grid>

    );

}