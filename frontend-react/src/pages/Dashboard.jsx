import {
    Typography,
    Grid,
    Paper,
    Box
} from "@mui/material";

const cards = [

    {
        titulo: "Clientes",
        valor: "128"
    },

    {
        titulo: "Equipos",
        valor: "315"
    },

    {
        titulo: "OT Abiertas",
        valor: "24"
    },

    {
        titulo: "OT Finalizadas",
        valor: "178"
    }

];

export default function Dashboard() {

    return (

        <>

            <Typography
                variant="h4"
                fontWeight="bold"
                mb={4}
            >

                Dashboard

            </Typography>

            <Grid container spacing={3}>

                {

                    cards.map((card) => (

                        <Grid
                            item
                            xs={12}
                            md={3}
                            key={card.titulo}
                        >

                            <Paper
                                elevation={3}
                                sx={{
                                    p:3,
                                    borderRadius:3
                                }}
                            >

                                <Typography
                                    color="text.secondary"
                                >
                                    {card.titulo}
                                </Typography>

                                <Typography
                                    variant="h3"
                                    fontWeight="bold"
                                >
                                    {card.valor}
                                </Typography>

                            </Paper>

                        </Grid>

                    ))

                }

            </Grid>

            <Box mt={5}>

                <Paper
                    sx={{
                        p:4,
                        borderRadius:3,
                        height:420
                    }}
                >

                    <Typography variant="h6">

                        Bienvenido al Sistema de Gestión SGG

                    </Typography>

                    <Typography mt={2}>

                        ERP para mantenimiento de equipos.

                    </Typography>

                </Paper>

            </Box>

        </>

    );

}