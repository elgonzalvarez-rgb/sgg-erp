import {
  Card,
  CardContent,
  Grid,
  Typography,
} from "@mui/material";

import { money } from "./utils";


export default function ReportSummaryCards({
  summary,
}) {
  const cards = [
    [
      "Compras emitidas",
      money(summary?.compras_emitidas),
    ],
    [
      "Facturado proveedores",
      money(summary?.facturado_proveedores),
    ],
    [
      "Pagos ejecutados",
      money(summary?.pagos_ejecutados),
    ],
    [
      "Saldo pendiente",
      money(summary?.saldo_pendiente),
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
