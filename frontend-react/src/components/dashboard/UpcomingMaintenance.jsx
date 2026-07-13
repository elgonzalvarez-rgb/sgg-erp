import { Card, CardContent, Typography } from "@mui/material";

export default function UpcomingMaintenance() {
  return (
    <Card>
      <CardContent>
        <Typography variant="h6">
          Próximos mantenimientos
        </Typography>

        <Typography color="text.secondary">
          No existen mantenimientos programados.
        </Typography>
      </CardContent>
    </Card>
  );
}