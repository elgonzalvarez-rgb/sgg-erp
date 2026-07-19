import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function TreasurySummaryCards({
  summary,
}) {
  const cards = [
    [
      "Cuentas por pagar",
      money(summary?.cuentas_por_pagar),
    ],
    [
      "Deuda vencida",
      money(summary?.deuda_vencida),
    ],
    [
      "Pagos próximos 7 días",
      money(
        summary?.pagos_programados_7_dias,
      ),
    ],
    [
      "Pagos ejecutados mes",
      money(
        summary?.pagos_ejecutados_mes,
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
