import { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Card,
  CardContent,
  CircularProgress,
  Grid,
  Stack,
  Typography,
} from "@mui/material";
import GroupsIcon from "@mui/icons-material/Groups";
import RequestQuoteIcon from "@mui/icons-material/RequestQuote";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import DirectionsCarFilledIcon from "@mui/icons-material/DirectionsCarFilled";

import { obtenerResumenComercial } from "../../api/commercialExperienceApi";

const money = (value) =>
  Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });

function MetricCard({ title, value, helper, icon }) {
  return (
    <Card sx={{ height: "100%" }}>
      <CardContent>
        <Stack direction="row" justifyContent="space-between" alignItems="center">
          <Box>
            <Typography variant="body2" color="text.secondary">
              {title}
            </Typography>
            <Typography variant="h4" sx={{ fontWeight: 700, mt: 0.5 }}>
              {value}
            </Typography>
            <Typography variant="caption" color="text.secondary">
              {helper}
            </Typography>
          </Box>
          {icon}
        </Stack>
      </CardContent>
    </Card>
  );
}

export default function ComercialExperienciaPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    obtenerResumenComercial()
      .then(setData)
      .catch(() => setError("No fue posible cargar el resumen comercial."));
  }, []);

  if (!data && !error) {
    return (
      <Stack alignItems="center" justifyContent="center" sx={{ minHeight: 320 }}>
        <CircularProgress />
      </Stack>
    );
  }

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          Comercial y experiencia del cliente
        </Typography>
        <Typography color="text.secondary">
          CRM operativo, cotizaciones, portal del cliente y comunicaciones.
        </Typography>
      </Box>

      {error && <Alert severity="error">{error}</Alert>}

      {data && (
        <>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={6} lg={3}>
              <MetricCard
                title="Clientes"
                value={data.total_clientes}
                helper={`${data.clientes_activos} activos`}
                icon={<GroupsIcon fontSize="large" />}
              />
            </Grid>
            <Grid item xs={12} sm={6} lg={3}>
              <MetricCard
                title="Cotizaciones abiertas"
                value={data.cotizaciones_abiertas}
                helper={money(data.monto_cotizado)}
                icon={<RequestQuoteIcon fontSize="large" />}
              />
            </Grid>
            <Grid item xs={12} sm={6} lg={3}>
              <MetricCard
                title="Cotizaciones aprobadas"
                value={data.cotizaciones_aprobadas}
                helper="Conversión comercial"
                icon={<CheckCircleIcon fontSize="large" />}
              />
            </Grid>
            <Grid item xs={12} sm={6} lg={3}>
              <MetricCard
                title="Pendientes de entrega"
                value={data.ordenes_pendientes_entrega}
                helper="Vehículos listos o finalizados"
                icon={<DirectionsCarFilledIcon fontSize="large" />}
              />
            </Grid>
          </Grid>

          <Alert severity="info">
            El backend también habilita una vista consolidada por cliente y una
            previsualización de mensajes para WhatsApp o correo. La integración
            con un proveedor externo queda desacoplada para no enviar mensajes
            reales sin configuración y autorización.
          </Alert>
        </>
      )}
    </Stack>
  );
}
