import {
    Paper,
    Grid,
    TextField
} from "@mui/material";

export default function FiltroVehiculos() {

    return (

        <Paper sx={{ p: 3 }}>

            <Grid container spacing={2}>

                <Grid item xs={12} md={6}>

                    <TextField
                        fullWidth
                        label="Buscar por patente"
                    />

                </Grid>

                <Grid item xs={12} md={6}>

                    <TextField
                        fullWidth
                        label="Buscar cliente"
                    />

                </Grid>

            </Grid>

        </Paper>

    );

}