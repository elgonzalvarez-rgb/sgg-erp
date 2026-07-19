import { useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  Grid,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import FactCheckIcon from "@mui/icons-material/FactCheck";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import ReplayIcon from "@mui/icons-material/Replay";
import TaskAltIcon from "@mui/icons-material/TaskAlt";
import RefreshIcon from "@mui/icons-material/Refresh";
import { cambiarEstadoOrden, listarOrdenesTrabajo } from "../../api/workOrdersApi";

const QUALITY_STATUS = "Control de calidad";
const READY_STATUS = "Terminada";

function errorMessage(error, fallback) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (detail?.message) return detail.message;
  return fallback;
}

function OrderCard({ order, mode, onAction, busy }) {
  const isQuality = mode === "quality";
  return (
    <Card variant="outlined" sx={{ height: "100%" }}>
      <CardContent>
        <Stack direction="row" justifyContent="space-between" alignItems="flex-start" spacing={1}>
          <Box>
            <Typography fontWeight={900}>{order.numero_ot}</Typography>
            <Typography variant="body2" color="text.secondary">
              {order.vehiculo?.patente || "Sin patente"} · {order.cliente?.nombre || "Sin cliente"}
            </Typography>
          </Box>
          <Chip size="small" color={isQuality ? "info" : "success"} label={order.estado} />
        </Stack>
        <Divider sx={{ my: 1.5 }} />
        <Typography variant="body2"><strong>Mecánico:</strong> {order.mecanico?.nombre || "Sin asignar"}</Typography>
        <Typography variant="body2"><strong>Prioridad:</strong> {order.prioridad || "Normal"}</Typography>
        <Typography variant="body2"><strong>Total:</strong> {Number(order.total || 0).toLocaleString("es-CL", { style: "currency", currency: "CLP" })}</Typography>
        <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mt: 2 }}>
          {isQuality ? (
            <>
              <Button
                size="small"
                variant="contained"
                color="success"
                startIcon={<TaskAltIcon />}
                disabled={busy}
                onClick={() => onAction("approve", order)}
              >
                Aprobar control
              </Button>
              <Button
                size="small"
                variant="outlined"
                color="warning"
                startIcon={<ReplayIcon />}
                disabled={busy}
                onClick={() => onAction("rework", order)}
              >
                Devolver a reparación
              </Button>
            </>
          ) : (
            <Button
              size="small"
              variant="contained"
              startIcon={<LocalShippingIcon />}
              disabled={busy}
              onClick={() => onAction("deliver", order)}
            >
              Registrar entrega
            </Button>
          )}
        </Stack>
      </CardContent>
    </Card>
  );
}

export default function QualityDeliveryPanel() {
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(false);
  const [busyId, setBusyId] = useState(null);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [dialog, setDialog] = useState({ open: false, action: null, order: null });
  const [comment, setComment] = useState("");

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const data = await listarOrdenesTrabajo({ limit: 200 });
      setOrders(Array.isArray(data) ? data : []);
    } catch (requestError) {
      setError(errorMessage(requestError, "No fue posible cargar control de calidad y entregas."));
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const qualityOrders = useMemo(() => orders.filter((item) => item.estado === QUALITY_STATUS), [orders]);
  const readyOrders = useMemo(() => orders.filter((item) => item.estado === READY_STATUS), [orders]);

  const openAction = (action, order) => {
    setComment("");
    setDialog({ open: true, action, order });
  };

  const closeDialog = () => {
    setDialog({ open: false, action: null, order: null });
    setComment("");
  };

  const confirmAction = async () => {
    const { action, order } = dialog;
    if (!action || !order) return;
    const configuration = {
      approve: { estado: READY_STATUS, label: "Control de calidad aprobado" },
      rework: { estado: "En reparación", label: "OT devuelta a reparación" },
      deliver: { estado: "Entregada", label: "Entrega registrada" },
    }[action];

    setBusyId(order.id);
    setError("");
    setSuccess("");
    try {
      await cambiarEstadoOrden(order.id, {
        estado: configuration.estado,
        comentario: comment.trim() || `${configuration.label} desde Control vivo del taller.`,
      });
      closeDialog();
      setSuccess(`${configuration.label} para ${order.numero_ot}.`);
      await load();
    } catch (requestError) {
      setError(errorMessage(requestError, "No fue posible actualizar la orden."));
    } finally {
      setBusyId(null);
    }
  };

  return (
    <Stack spacing={2}>
      <Stack direction={{ xs: "column", sm: "row" }} justifyContent="space-between" alignItems={{ xs: "flex-start", sm: "center" }} spacing={1}>
        <Box>
          <Typography variant="h5" fontWeight={900}>Control de calidad y entrega</Typography>
          <Typography color="text.secondary">Cierre operacional de la OT antes de entregar el vehículo al cliente.</Typography>
        </Box>
        <Button startIcon={<RefreshIcon />} onClick={load} disabled={loading}>Actualizar</Button>
      </Stack>

      {error && <Alert severity="error" onClose={() => setError("")}>{error}</Alert>}
      {success && <Alert severity="success" onClose={() => setSuccess("")}>{success}</Alert>}

      <Grid container spacing={2}>
        <Grid item xs={12} sm={6}>
          <Card><CardContent><Typography color="text.secondary">Pendientes de control de calidad</Typography><Typography variant="h4" fontWeight={900}>{qualityOrders.length}</Typography></CardContent></Card>
        </Grid>
        <Grid item xs={12} sm={6}>
          <Card><CardContent><Typography color="text.secondary">Vehículos listos para entrega</Typography><Typography variant="h4" fontWeight={900}>{readyOrders.length}</Typography></CardContent></Card>
        </Grid>
      </Grid>

      <Card>
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
            <Box><Typography variant="h6" fontWeight={800}>Control de calidad</Typography><Typography color="text.secondary">Aprueba la reparación o devuelve la OT al taller con observaciones.</Typography></Box>
            <Chip icon={<FactCheckIcon />} color="info" label={`${qualityOrders.length} pendientes`} />
          </Stack>
          <Grid container spacing={2}>
            {qualityOrders.map((order) => <Grid item xs={12} md={6} lg={4} key={order.id}><OrderCard order={order} mode="quality" onAction={openAction} busy={busyId === order.id} /></Grid>)}
          </Grid>
          {!qualityOrders.length && <Alert severity="success">No existen OT pendientes de control de calidad.</Alert>}
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 2 }}>
            <Box><Typography variant="h6" fontWeight={800}>Listos para entrega</Typography><Typography color="text.secondary">Registra la salida y deja trazabilidad de la entrega al cliente.</Typography></Box>
            <Chip icon={<LocalShippingIcon />} color="success" label={`${readyOrders.length} listos`} />
          </Stack>
          <Grid container spacing={2}>
            {readyOrders.map((order) => <Grid item xs={12} md={6} lg={4} key={order.id}><OrderCard order={order} mode="delivery" onAction={openAction} busy={busyId === order.id} /></Grid>)}
          </Grid>
          {!readyOrders.length && <Alert severity="info">No hay vehículos listos para entrega.</Alert>}
        </CardContent>
      </Card>

      <Dialog open={dialog.open} onClose={closeDialog} fullWidth maxWidth="sm">
        <DialogTitle>
          {dialog.action === "approve" && "Aprobar control de calidad"}
          {dialog.action === "rework" && "Devolver a reparación"}
          {dialog.action === "deliver" && "Registrar entrega"}
          {dialog.order ? ` · ${dialog.order.numero_ot}` : ""}
        </DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ mt: 1 }}>
            <Alert severity={dialog.action === "rework" ? "warning" : "info"}>
              La acción actualizará el estado y quedará registrada en el historial de la OT.
            </Alert>
            <TextField
              label={dialog.action === "rework" ? "Observación obligatoria recomendada" : "Observación de cierre"}
              value={comment}
              onChange={(event) => setComment(event.target.value)}
              multiline
              minRows={3}
              inputProps={{ maxLength: 1000 }}
              fullWidth
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={closeDialog}>Cancelar</Button>
          <Button variant="contained" color={dialog.action === "rework" ? "warning" : "primary"} onClick={confirmAction} disabled={busyId !== null}>
            Confirmar
          </Button>
        </DialogActions>
      </Dialog>
    </Stack>
  );
}
