import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Stack,
  Typography,
} from "@mui/material";
import HistoryIcon from "@mui/icons-material/History";
import RefreshIcon from "@mui/icons-material/Refresh";

function relativeTime(value) {
  if (!value) return "sin fecha";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "sin fecha";

  const seconds = Math.max(1, Math.round((Date.now() - date.getTime()) / 1000));
  if (seconds < 60) return "hace unos segundos";

  const minutes = Math.round(seconds / 60);
  if (minutes < 60) return `hace ${minutes} min`;

  const hours = Math.round(minutes / 60);
  if (hours < 24) return `hace ${hours} h`;

  return date.toLocaleDateString("es-CL", {
    day: "2-digit",
    month: "short",
    hour: "2-digit",
    minute: "2-digit",
  });
}

function actionLabel(action) {
  const labels = {
    CREATE: "Creado",
    CREATED: "Creado",
    UPDATE: "Actualizado",
    UPDATED: "Actualizado",
    DELETE: "Eliminado",
    DELETED: "Eliminado",
    STATUS_CHANGE: "Cambio de estado",
    SCHEDULED: "Programado",
    RESCHEDULED: "Reprogramado",
  };
  return labels[String(action || "").toUpperCase()] || action || "Actividad";
}

export default function OperationalActivityTimeline({
  items = [],
  loading = false,
  error = "",
  onReload,
  limit = 8,
}) {
  if (loading) {
    return (
      <Stack sx={{ py: 5, alignItems: "center" }}>
        <CircularProgress size={30} />
        <Typography variant="body2" color="text.secondary" sx={{ mt: 1.5 }}>
          Consultando actividad del taller...
        </Typography>
      </Stack>
    );
  }

  if (error) {
    return (
      <Alert
        severity="warning"
        action={
          <Button color="inherit" size="small" onClick={onReload}>
            Reintentar
          </Button>
        }
      >
        {error}
      </Alert>
    );
  }

  const visible = items.slice(0, limit);
  if (visible.length === 0) {
    return (
      <Stack sx={{ py: 4, alignItems: "center", textAlign: "center" }}>
        <HistoryIcon color="disabled" sx={{ fontSize: 42 }} />
        <Typography sx={{ mt: 1, fontWeight: 750 }}>
          Aún no hay actividad operativa
        </Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5 }}>
          Las recepciones, órdenes y cambios de agenda aparecerán aquí.
        </Typography>
        <Button size="small" startIcon={<RefreshIcon />} sx={{ mt: 1.5 }} onClick={onReload}>
          Actualizar
        </Button>
      </Stack>
    );
  }

  return (
    <Stack>
      {visible.map((item, index) => (
        <Stack
          key={item.id}
          direction="row"
          gap={1.5}
          sx={{ position: "relative", pb: index === visible.length - 1 ? 0 : 2.25 }}
        >
          <Stack sx={{ position: "relative", alignItems: "center" }}>
            <Box
              sx={{
                width: 36,
                height: 36,
                borderRadius: "50%",
                display: "grid",
                placeItems: "center",
                bgcolor: "primary.main",
                color: "primary.contrastText",
                zIndex: 1,
              }}
            >
              <HistoryIcon sx={{ fontSize: 19 }} />
            </Box>
            {index !== visible.length - 1 && (
              <Box
                sx={{
                  position: "absolute",
                  top: 36,
                  bottom: -3,
                  width: 2,
                  bgcolor: "divider",
                }}
              />
            )}
          </Stack>

          <Box sx={{ minWidth: 0, flex: 1, pt: 0.1 }}>
            <Stack direction="row" gap={1} sx={{ alignItems: "center", flexWrap: "wrap" }}>
              <Typography sx={{ fontWeight: 760, lineHeight: 1.25 }}>
                {item.description || `${actionLabel(item.action)} en ${item.entity_type}`}
              </Typography>
              <Chip size="small" variant="outlined" label={actionLabel(item.action)} />
            </Stack>

            <Typography variant="caption" color="text.secondary" sx={{ display: "block", mt: 0.45 }}>
              {item.actor || "Sistema"} · {relativeTime(item.created_at)}
            </Typography>

            <Typography variant="caption" color="text.disabled" sx={{ display: "block", mt: 0.2 }}>
              {item.entity_type} #{item.entity_id}
              {item.correlation_id ? ` · ${item.correlation_id.slice(0, 8)}` : ""}
            </Typography>
          </Box>
        </Stack>
      ))}
    </Stack>
  );
}
