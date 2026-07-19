import {
    Grid,
    Paper,
    TextField
} from "@mui/material";

export default function FiltroInventario() {

    return (

        <Paper sx={{ p: 3 }}>

            <Grid container spacing={2}>

                <Grid size={{ xs: 12, md: 6, }}>

                    <TextField

                        fullWidth

                        label="Buscar Código"

                    />

                </Grid>

                <Grid size={{ xs: 12, md: 6, }}>

                    <TextField

                        fullWidth

                        label="Buscar Nombre"

                    />

                </Grid>

            </Grid>

        </Paper>

    );

}