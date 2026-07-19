import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function ScheduleSummaryCards({
  summary,
}) {
  const cards = [
    [
      "Pendientes de aprobación",
      summary?.pendientes_aprobacion || 0,
    ],
    [
      "Pagos aprobados",
      summary?.aprobados || 0,
    ],
    [
      "Programados esta semana",
      money(
        summary?.monto_programado_semana,
      ),
    ],
    [
      "Monto aprobado",
      money(summary?.monto_aprobado),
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
