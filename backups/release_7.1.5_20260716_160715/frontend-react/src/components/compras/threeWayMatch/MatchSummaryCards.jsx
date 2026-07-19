import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function MatchSummaryCards({
  summary,
}) {
  const cards = [
    ["Conciliadas", summary?.conciliadas || 0],
    [
      "Con advertencias",
      summary?.con_advertencias || 0,
    ],
    ["Bloqueadas", summary?.bloqueadas || 0],
    [
      "Monto con diferencias",
      money(summary?.monto_con_diferencias),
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
