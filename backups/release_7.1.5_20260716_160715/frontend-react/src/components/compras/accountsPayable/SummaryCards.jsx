import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function SummaryCards({
  summary,
}) {
  const cards = [
    [
      "Total pendiente",
      money(summary?.total_pendiente),
    ],
    [
      "Total vencido",
      money(summary?.total_vencido),
    ],
    [
      "Vence en 7 días",
      money(summary?.vence_7_dias),
    ],
    [
      "Pagos del mes",
      money(summary?.pagos_mes),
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
                sx={{
                  fontWeight: 700,
                  mt: 0.5,
                }}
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
