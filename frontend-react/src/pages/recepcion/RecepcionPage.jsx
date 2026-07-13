import {
    Box,
    Grid,
    Typography,
    Button
} from "@mui/material";

import ClienteCard from "./ClienteCard";
import VehiculoCard from "./VehiculoCard";
import ChecklistCard from "./ChecklistCard";

export default function RecepcionPage() {

    return (

        <Box>

            <Typography
                variant="h4"
                fontWeight="bold"
                mb={4}
            >

                Recepción de Vehículos

            </Typography>

            <Grid
                container
                spacing={3}
            >

                <Grid item xs={12} md={6}>

                    <ClienteCard/>

                </Grid>

                <Grid item xs={12} md={6}>

                    <VehiculoCard/>

                </Grid>

                <Grid item xs={12}>

                    <ChecklistCard/>

                </Grid>

                <Grid item xs={12}>

                    <Button
                        variant="contained"
                        size="large"
                    >

                        Generar Orden de Trabajo

                    </Button>

                </Grid>

            </Grid>

        </Box>

    );

}