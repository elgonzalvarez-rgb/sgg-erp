import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function BudgetSummaryCards({
  summary,
}) {
  const cards = [
    [
      "Presupuestado",
      money(summary?.presupuestado_total),
    ],
    [
      "Ejecutado",
      money(summary?.ejecutado_total),
    ],
    [
      "Disponible",
      money(summary?.disponible_total),
    ],
    [
      "Ejecución",
      `${Number(
        summary?.porcentaje_ejecucion || 0,
      ).toFixed(1)}%`,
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
