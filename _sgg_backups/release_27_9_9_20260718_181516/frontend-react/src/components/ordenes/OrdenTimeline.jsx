import { Box, Card, CardContent, Chip, Divider, Stack, Typography } from "@mui/material";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import RadioButtonUncheckedIcon from "@mui/icons-material/RadioButtonUnchecked";

const COMMERCIAL_STAGES = [
  "Recepción",
  "Diagnóstico",
  "Cotización",
  "Aprobación",
  "Reparación",
  "Control de calidad",
  "Entrega",
  "Facturación",
];

const INTERNAL_STAGES = [
  "Recepción",
  "Diagnóstico",
  "Ejecución técnica",
  "Control de calidad",
  "Conformidad",
  "Cierre técnico",
];

const STATUS_INDEX = {
  recepcionada: 0,
  pendiente: 0,
  diagnóstico: 1,
  diagnosticada: 1,
  cotización: 2,
  cotizada: 2,
  aprobada: 3,
  reparación: 4,
  "en reparación": 4,
  ejecucion: 4,
  "control de calidad": 5,
  terminada: 5,
  entregada: 6,
  facturada: 7,
  cerrada: 7,
};

function currentIndex(status) {
  const normalized = String(status || "").trim().toLowerCase();
  if (Object.prototype.hasOwnProperty.call(STATUS_INDEX, normalized)) return STATUS_INDEX[normalized];
  const match = Object.entries(STATUS_INDEX).find(([key]) => normalized.includes(key));
  return match ? match[1] : 0;
}

function internalIndex(status) {
  const normalized = String(status || "").trim().toLowerCase();
  if (normalized.includes("recepción")) return 0;
  if (normalized.includes("diagnóstico")) return 1;
  if (normalized.includes("reparación") || normalized.includes("repuesto") || normalized.includes("pausada")) return 2;
  if (normalized.includes("control de calidad")) return 3;
  if (normalized.includes("terminada")) return 4;
  if (normalized.includes("entregada") || normalized.includes("cerrada")) return 5;
  return 0;
}

export default function OrdenTimeline({ order }) {
  const internal = order?.modalidad_operacion === "MANTENIMIENTO_ACTIVO_PROPIO";
  const stages = internal ? INTERNAL_STAGES : COMMERCIAL_STAGES;
  const activeIndex = internal ? internalIndex(order?.estado) : currentIndex(order?.estado);
  const history = Array.isArray(order?.historial) ? [...order.historial] : [];
  history.sort((a, b) => new Date(b.fecha || b.created_at || 0) - new Date(a.fecha || a.created_at || 0));

  return (
    <Card variant="outlined" sx={{ mb: 2 }}>
      <CardContent>
        <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" gap={1}>
          <Box>
            <Typography variant="h6" fontWeight={800}>Timeline de la orden</Typography>
            <Typography variant="body2" color="text.secondary">
              {internal
                ? "Trazabilidad técnica del activo propio, sin etapas comerciales."
                : "Trazabilidad del proceso desde la recepción hasta el cierre administrativo."}
            </Typography>
          </Box>
          <Chip color="info" label={order?.estado || "Sin estado"} />
        </Stack>
        <Divider sx={{ my: 2 }} />

        <Box sx={{ overflowX: "auto", pb: 1 }}>
          <Stack direction="row" sx={{ minWidth: 900 }} alignItems="flex-start">
            {stages.map((stage, index) => {
              const completed = index <= activeIndex;
              return (
                <Stack key={stage} alignItems="center" sx={{ flex: 1, position: "relative" }}>
                  {index < stages.length - 1 && (
                    <Box
                      sx={{
                        position: "absolute",
                        top: 11,
                        left: "50%",
                        width: "100%",
                        height: 2,
                        bgcolor: index < activeIndex ? "success.main" : "divider",
                      }}
                    />
                  )}
                  <Box sx={{ zIndex: 1, bgcolor: "background.paper", px: 0.5, color: completed ? "success.main" : "text.disabled" }}>
                    {completed ? <CheckCircleIcon fontSize="small" /> : <RadioButtonUncheckedIcon fontSize="small" />}
                  </Box>
                  <Typography variant="caption" fontWeight={completed ? 800 : 500} textAlign="center" mt={0.5}>
                    {stage}
                  </Typography>
                </Stack>
              );
            })}
          </Stack>
        </Box>

        {history.length > 0 && (
          <>
            <Divider sx={{ my: 2 }} />
            <Typography variant="subtitle2" fontWeight={800} mb={1}>Actividad reciente</Typography>
            <Stack spacing={1}>
              {history.slice(0, 5).map((event, index) => (
                <Stack key={event.id || `${event.fecha}-${index}`} direction={{ xs: "column", md: "row" }} justifyContent="space-between" gap={0.5}>
                  <Box>
                    <Typography variant="body2" fontWeight={700}>
                      {event.accion || event.estado || event.descripcion || "Actualización de OT"}
                    </Typography>
                    <Typography variant="caption" color="text.secondary">
                      {event.usuario?.nombre || event.usuario_nombre || "Sistema"}
                      {event.comentario ? ` · ${event.comentario}` : ""}
                    </Typography>
                  </Box>
                  <Typography variant="caption" color="text.secondary">
                    {event.fecha || event.created_at
                      ? new Date(event.fecha || event.created_at).toLocaleString("es-CL")
                      : ""}
                  </Typography>
                </Stack>
              ))}
            </Stack>
          </>
        )}
      </CardContent>
    </Card>
  );
}
