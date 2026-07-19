import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function BankSummaryCards({
  summary,
}) {
  const cards = [
    [
      "Pendientes",
      summary?.movimientos_pendientes || 0,
    ],
    [
      "Conciliados",
      summary?.movimientos_conciliados || 0,
    ],
    [
      "Monto pendiente",
      money(summary?.monto_pendiente),
    ],
    [
      "Pagos sin conciliar",
      summary?.pagos_sin_conciliar || 0,
    ],
  ];

  return (
    <Grid
      container
      spacing={2}
      sx={{ mb: 3 }}
    >
      {cards.map(([label, value]) => (
        <Grid
          item
          xs={12}
          sm={6}
          lg={3}
          key={label}
        >
          <Card sx={{ height: "100%" }}>
            <CardContent>
              <Typography
                variant="body2"
                color="text.secondary"
              >
                {label}
              </Typography>

              <Typography
                variant="h5"
                sx={{ fontWeight: 700 }}
              >
                {value}
              </Typography>
            </CardContent>
          </Card>
        </Grid>
      ))}
    </Grid>
  );
}
