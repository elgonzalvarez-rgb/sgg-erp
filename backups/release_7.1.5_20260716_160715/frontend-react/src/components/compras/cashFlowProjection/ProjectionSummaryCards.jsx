import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function ProjectionSummaryCards({
  summary,
}) {
  const cards = [
    [
      "Saldo inicial",
      money(summary?.saldo_inicial),
    ],
    [
      "Ingresos proyectados",
      money(
        summary?.ingresos_proyectados,
      ),
    ],
    [
      "Egresos proyectados",
      money(
        summary?.egresos_proyectados,
      ),
    ],
    [
      "Saldo final",
      money(
        summary?.saldo_final_proyectado,
      ),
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
