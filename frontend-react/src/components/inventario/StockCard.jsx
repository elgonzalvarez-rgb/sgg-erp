import {
    Card,
    CardContent,
    Typography,
    Grid
} from "@mui/material";

export default function StockCard({ stock }) {

    const datos = Array.isArray(stock)
        ? stock
        : [];

    return (

        <Card>

            <CardContent>

                <Typography
                    variant="h6"
                    fontWeight="bold"
                    mb={2}
                >
                    Resumen Inventario
                </Typography>

                <Grid container spacing={2}>

                    <Grid size={{ xs: 6, }}>

                        <Typography variant="body2">

                            Productos

                        </Typography>

                        <Typography variant="h4">

                            {datos.length}

                        </Typography>

                    </Grid>

                    <Grid size={{ xs: 6, }}>

                        <Typography variant="body2">

                            Stock Bajo

                        </Typography>

                        <Typography
                            variant="h4"
                            color="error"
                        >

                            {

                                datos.filter(

                                    item =>

                                        Number(item.stock) <= Number(item.stock_minimo)

                                ).length

                            }

                        </Typography>

                    </Grid>

                </Grid>

            </CardContent>

        </Card>

    );

}