import { useEffect, useMemo, useState } from "react";
import {
  Alert,
  Avatar,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  FormControl,
  Grid,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import EngineeringIcon from "@mui/icons-material/Engineering";
import AssignmentIndIcon from "@mui/icons-material/AssignmentInd";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import PauseIcon from "@mui/icons-material/Pause";
import ReplayIcon from "@mui/icons-material/Replay";
import TaskAltIcon from "@mui/icons-material/TaskAlt";
import BuildCircleIcon from "@mui/icons-material/BuildCircle";
import {
  getAvailableMechanics,
  getWorkshopBoard,
  getWorkshopSummary,
} from "../../api/workshopControlApi";
import QualityDeliveryPanel from "../../components/taller/QualityDeliveryPanel";
import {
  asignarMecanico,
  finalizarEjecucionOrden,
  iniciarEjecucionOrden,
  listarOrdenesTrabajo,
  obtenerEjecucionOrden,
  pausarEjecucionOrden,
  reanudarEjecucionOrden,
} from "../../api/workOrdersApi";

const FINAL_STATES = new Set([
  "Cerrada",
  "Cerrado",
  "Completada",
  "Completado",
  "Entregada",
  "Entregado",
  "Cancelada",
  "Cancelado",
  "Facturada",
  "Facturado",
]);

function formatAvailableSince(value) {
  if (!value) return "Sin actividad previa registrada";
  const date = new Date(value);
  if (Number.isNaN(date.getTime())) return "Disponibilidad confirmada";
  const minutes = Math.max(Math.floor((Date.now() - date.getTime()) / 60000), 0);
  if (minutes < 60) return `Disponible hace ${minutes} min`;
  const hours = Math.floor(minutes / 60);
  if (hours < 24) return `Disponible hace ${hours} h`;
  return `Disponible desde ${date.toLocaleDateString()}`;
}

function formatDuration(totalSeconds = 0) {
  const seconds = Math.max(Number(totalSeconds) || 0, 0);
  const hours = Math.floor(seconds / 3600);
  const minutes = Math.floor((seconds % 3600) / 60);
  return `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}`;
}

function getErrorMessage(error, fallback) {
  const detail = error?.response?.data?.detail;
  if (typeof detail === "string") return detail;
  if (detail?.message) return detail.message;
  return fallback;
}

function quoteApproved(order) {
  const status = String(
    order?.presupuesto_estado ||
    order?.cotizacion_estado ||
    order?.quote_status ||
    order?.estado_presupuesto ||
    "",
  ).toUpperCase();
  return status === "APROBADA" || status === "APROBADO";
}

export default function ControlTallerPage({ embedded = false }) {
  const [summary, setSummary] = useState(null);
  const [events, setEvents] = useState([]);
  const [availableMechanics, setAvailableMechanics] = useState([]);
  const [workOrders, setWorkOrders] = useState([]);
  const [executionByOrder, setExecutionByOrder] = useState({});
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [success, setSuccess] = useState("");
  const [busyOrderId, setBusyOrderId] = useState(null);
  const [assignDialog, setAssignDialog] = useState({ open: false, mechanic: null });
  const [selectedWorkOrderId, setSelectedWorkOrderId] = useState("");
  const [actionDialog, setActionDialog] = useState({
    open: false,
    action: null,
    order: null,
  });
  const [actionComment, setActionComment] = useState("");

  const load = async ({ quiet = false } = {}) => {
    if (!quiet) setLoading(true);
    setError("");
    try {
      const [summaryData, boardData, mechanicsData, workOrdersData] = await Promise.all([
        getWorkshopSummary(),
        getWorkshopBoard(),
        getAvailableMechanics(),
        listarOrdenesTrabajo({ limit: 200 }),
      ]);
      const normalizedOrders = Array.isArray(workOrdersData) ? workOrdersData : [];
      setSummary(summaryData);
      setEvents(Array.isArray(boardData) ? boardData : []);
      setAvailableMechanics(Array.isArray(mechanicsData) ? mechanicsData : []);
      setWorkOrders(normalizedOrders);

      const assignedOpenOrders = normalizedOrders.filter(
        (order) => order.mecanico && !FINAL_STATES.has(order.estado),
      );
      const executionEntries = await Promise.all(
        assignedOpenOrders.slice(0, 40).map(async (order) => {
          try {
            return [order.id, await obtenerEjecucionOrden(order.id)];
          } catch {
            return [order.id, null];
          }
        }),
      );
      setExecutionByOrder(Object.fromEntries(executionEntries));
    } catch (requestError) {
      setError(getErrorMessage(requestError, "No fue posible cargar el control del taller."));
    } finally {
      if (!quiet) setLoading(false);
    }
  };

  useEffect(() => {
    load();
  }, []);

  const unassignedOrders = useMemo(
    () =>
      workOrders.filter(
        (order) => !order.mecanico && !FINAL_STATES.has(order.estado),
      ),
    [workOrders],
  );

  const assignedOpenOrders = useMemo(
    () =>
      workOrders.filter(
        (order) => order.mecanico && !FINAL_STATES.has(order.estado),
      ),
    [workOrders],
  );

  const workingCount = useMemo(
    () =>
      Object.values(executionByOrder).filter(
        (execution) => execution?.active?.estado === "EN_CURSO",
      ).length,
    [executionByOrder],
  );

  const pausedCount = useMemo(
    () =>
      Object.values(executionByOrder).filter(
        (execution) => execution?.active?.estado === "PAUSADA",
      ).length,
    [executionByOrder],
  );

  const openAssignDialog = (mechanic) => {
    setSelectedWorkOrderId("");
    setAssignDialog({ open: true, mechanic });
  };

  const closeAssignDialog = () => {
    setAssignDialog({ open: false, mechanic: null });
    setSelectedWorkOrderId("");
  };

  const handleAssign = async () => {
    const mechanic = assignDialog.mechanic;
    const orderId = Number(selectedWorkOrderId);
    if (!mechanic || !orderId) return;
    setBusyOrderId(orderId);
    setError("");
    setSuccess("");
    try {
      await asignarMecanico(orderId, {
        mecanico_id: mechanic.id,
        comentario: `Asignación realizada desde Control vivo del taller a ${mechanic.name}.`,
      });
      closeAssignDialog();
      setSuccess(`OT asignada correctamente a ${mechanic.name}.`);
      await load({ quiet: true });
    } catch (requestError) {
      setError(getErrorMessage(requestError, "No fue posible asignar la OT."));
    } finally {
      setBusyOrderId(null);
    }
  };

  const openActionDialog = (action, order) => {
    setActionComment("");
    setActionDialog({ open: true, action, order });
  };

  const closeActionDialog = () => {
    setActionDialog({ open: false, action: null, order: null });
    setActionComment("");
  };

  const executeAction = async () => {
    const { action, order } = actionDialog;
    if (!action || !order) return;
    if (action === "start" && !quoteApproved(order)) {
      setError("La OT está preasignada, pero no puede iniciar hasta que el presupuesto esté aprobado.");
      closeActionDialog();
      return;
    }
    const actions = {
      start: iniciarEjecucionOrden,
      pause: pausarEjecucionOrden,
      resume: reanudarEjecucionOrden,
      finish: finalizarEjecucionOrden,
    };
    const labels = {
      start: "Trabajo iniciado",
      pause: "Trabajo pausado",
      resume: "Trabajo reanudado",
      finish: "Trabajo finalizado",
    };
    setBusyOrderId(order.id);
    setError("");
    setSuccess("");
    try {
      await actions[action](order.id, actionComment || null);
      closeActionDialog();
      setSuccess(`${labels[action]} en ${order.numero_ot}.`);
      await load({ quiet: true });
    } catch (requestError) {
      setError(getErrorMessage(requestError, "No fue posible actualizar la ejecución."));
    } finally {
      setBusyOrderId(null);
    }
  };

  if (loading) {
    return (
      <Box sx={{ display: "grid", placeItems: "center", minHeight: 320 }}>
        <CircularProgress />
      </Box>
    );
  }

  const mechanicIndicators = [
    ["Disponibles", availableMechanics.length],
    ["Trabajando", workingCount || summary?.mechanic_status?.working || 0],
    ["Pausados", pausedCount],
    ["OT esperando mecánico", unassignedOrders.length],
  ];

  return (
    <Stack spacing={3}>
      <Stack direction="row" justifyContent="space-between" alignItems="center">
        <Box>
          <Typography variant={embedded ? "h5" : "h4"} fontWeight={800}>
            Control del taller unificado
          </Typography>
          <Typography color="text.secondary">
            Preasigna mecánicos a OT pendientes. El trabajo solo puede comenzar cuando el presupuesto esté aprobado.
          </Typography>
        </Box>
        <Button startIcon={<RefreshIcon />} onClick={() => load()}>
          Actualizar taller
        </Button>
      </Stack>

      {error && <Alert severity="error" onClose={() => setError("")}>{error}</Alert>}
      {success && <Alert severity="success" onClose={() => setSuccess("")}>{success}</Alert>}

      <Grid container spacing={2}>
        {mechanicIndicators.map(([label, value]) => (
          <Grid item xs={12} sm={6} lg={3} key={label}>
            <Card>
              <CardContent>
                <Typography color="text.secondary">{label}</Typography>
                <Typography variant="h4" fontWeight={800}>{value}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Card>
        <CardContent>
          <Stack
            direction={{ xs: "column", sm: "row" }}
            justifyContent="space-between"
            alignItems={{ xs: "flex-start", sm: "center" }}
            spacing={1}
            sx={{ mb: 2 }}
          >
            <Box>
              <Typography variant="h6" fontWeight={800}>
                Mecánicos disponibles sin OT en ejecución
              </Typography>
              <Typography color="text.secondary">
                Selecciona un mecánico y asígnale una OT pendiente desde el mismo tablero.
              </Typography>
            </Box>
            <Chip icon={<EngineeringIcon />} color="success" label={`${availableMechanics.length} disponibles`} />
          </Stack>

          <Grid container spacing={2}>
            {availableMechanics.map((mechanic) => (
              <Grid item xs={12} md={6} lg={4} key={mechanic.id}>
                <Card variant="outlined" sx={{ height: "100%" }}>
                  <CardContent>
                    <Stack direction="row" spacing={1.5} alignItems="center">
                      <Avatar><EngineeringIcon /></Avatar>
                      <Box sx={{ minWidth: 0 }}>
                        <Typography fontWeight={800} noWrap>{mechanic.name}</Typography>
                        <Typography variant="body2" color="text.secondary" noWrap>
                          {mechanic.specialty || mechanic.role}
                        </Typography>
                      </Box>
                    </Stack>
                    <Divider sx={{ my: 1.5 }} />
                    <Stack spacing={0.75}>
                      <Chip size="small" color="success" label="Disponible" sx={{ alignSelf: "flex-start" }} />
                      <Typography variant="body2">{formatAvailableSince(mechanic.available_since)}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        OT pendientes asignadas: {mechanic.pending_work_orders ?? 0}
                      </Typography>
                      <Typography variant="body2" color="text.secondary">
                        Última OT: {mechanic.last_work_order?.number || "Sin registro"}
                      </Typography>
                    </Stack>
                    <Button
                      fullWidth
                      variant="contained"
                      startIcon={<AssignmentIndIcon />}
                      sx={{ mt: 2 }}
                      onClick={() => openAssignDialog(mechanic)}
                      disabled={unassignedOrders.length === 0}
                    >
                      {unassignedOrders.length ? "Asignar OT" : "Sin OT pendientes"}
                    </Button>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>

          {availableMechanics.length === 0 && (
            <Alert severity="info">
              No hay mecánicos disponibles: todos tienen una OT en ejecución o no hay usuarios mecánicos activos.
            </Alert>
          )}
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" spacing={1} sx={{ mb: 2 }}>
            <Box>
              <Typography variant="h6" fontWeight={800}>Ejecución de trabajos</Typography>
              <Typography color="text.secondary">
                Inicia, pausa, reanuda o finaliza el trabajo de cada OT asignada.
              </Typography>
            </Box>
            <Chip icon={<BuildCircleIcon />} label={`${assignedOpenOrders.length} OT asignadas`} />
          </Stack>

          <Grid container spacing={2}>
            {assignedOpenOrders.map((order) => {
              const execution = executionByOrder[order.id];
              const active = execution?.active;
              const status = active?.estado || "ASIGNADA";
              return (
                <Grid item xs={12} md={6} lg={4} key={order.id}>
                  <Card variant="outlined" sx={{ height: "100%" }}>
                    <CardContent>
                      <Stack direction="row" justifyContent="space-between" alignItems="flex-start" spacing={1}>
                        <Box>
                          <Typography fontWeight={900}>{order.numero_ot}</Typography>
                          <Typography variant="body2" color="text.secondary">
                            {order.vehiculo?.patente || "Sin patente"} · {order.cliente?.nombre || "Sin cliente"}
                          </Typography>
                        </Box>
                        <Chip
                          size="small"
                          color={status === "EN_CURSO" ? "error" : status === "PAUSADA" ? "warning" : "default"}
                          label={status === "EN_CURSO" ? "Trabajando" : status === "PAUSADA" ? "Pausado" : "Asignado"}
                        />
                      </Stack>
                      <Divider sx={{ my: 1.5 }} />
                      <Typography variant="body2"><strong>Mecánico:</strong> {order.mecanico?.nombre}</Typography>
                      <Typography variant="body2"><strong>Estado OT:</strong> {order.estado}</Typography>
                      <Typography variant="body2"><strong>Tiempo registrado:</strong> {formatDuration(execution?.total_seconds)}</Typography>
                      <Stack direction="row" spacing={1} flexWrap="wrap" useFlexGap sx={{ mt: 2 }}>
                        {!active && (
                          <Button size="small" variant="contained" startIcon={<PlayArrowIcon />} onClick={() => openActionDialog("start", order)}>
                            Iniciar
                          </Button>
                        )}
                        {active?.estado === "EN_CURSO" && (
                          <Button size="small" color="warning" variant="contained" startIcon={<PauseIcon />} onClick={() => openActionDialog("pause", order)}>
                            Pausar
                          </Button>
                        )}
                        {active?.estado === "PAUSADA" && (
                          <Button size="small" variant="contained" startIcon={<ReplayIcon />} onClick={() => openActionDialog("resume", order)}>
                            Reanudar
                          </Button>
                        )}
                        {active && (
                          <Button size="small" color="success" variant="outlined" startIcon={<TaskAltIcon />} onClick={() => openActionDialog("finish", order)}>
                            Finalizar
                          </Button>
                        )}
                      </Stack>
                    </CardContent>
                  </Card>
                </Grid>
              );
            })}
          </Grid>

          {assignedOpenOrders.length === 0 && (
            <Alert severity="info">No hay OT abiertas con mecánico asignado.</Alert>
          )}
        </CardContent>
      </Card>

      <QualityDeliveryPanel />

      <Grid container spacing={2}>
        {[["Bahías", summary?.resources?.bays], ["Elevadores", summary?.resources?.lifts]].map(([label, value]) => (
          <Grid item xs={12} md={6} key={label}>
            <Card>
              <CardContent>
                <Typography color="text.secondary">{label}</Typography>
                <Typography variant="h4" fontWeight={800}>{value?.available ?? 0} disponibles</Typography>
                <Typography>{value?.occupied ?? 0} ocupados de {value?.total ?? 0}</Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

      <Card>
        <CardContent>
          <Typography variant="h6" fontWeight={800}>Carga de hoy</Typography>
          <Typography variant="h3" fontWeight={900}>{summary?.capacity?.occupation_percent ?? 0}%</Typography>
          <Typography color="text.secondary">
            {summary?.capacity?.committed_hours ?? 0} h comprometidas de {summary?.capacity?.available_hours ?? 0} h disponibles
          </Typography>
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Typography variant="h6" fontWeight={800} sx={{ mb: 2 }}>Programación activa</Typography>
          <Stack spacing={1}>
            {events.slice(0, 20).map((event) => (
              <Stack key={event.id} direction={{ xs: "column", sm: "row" }} justifyContent="space-between" sx={{ p: 1.5, border: "1px solid", borderColor: "divider", borderRadius: 2 }}>
                <Box>
                  <Typography fontWeight={700}>{event.title}</Typography>
                  <Typography variant="body2" color="text.secondary">
                    {new Date(event.start_at).toLocaleString()} · {event.estimated_hours} h
                  </Typography>
                </Box>
                <Chip label={event.status} />
              </Stack>
            ))}
            {events.length === 0 && <Typography color="text.secondary">No hay actividades programadas.</Typography>}
          </Stack>
        </CardContent>
      </Card>

      <Dialog open={assignDialog.open} onClose={closeAssignDialog} fullWidth maxWidth="sm">
        <DialogTitle>Asignar OT a {assignDialog.mechanic?.name}</DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ mt: 1 }}>
            <Alert severity="info">
              La asignación quedará registrada en el historial de la OT.
            </Alert>
            <FormControl fullWidth>
              <InputLabel id="work-order-select-label">Orden de trabajo</InputLabel>
              <Select
                labelId="work-order-select-label"
                value={selectedWorkOrderId}
                label="Orden de trabajo"
                onChange={(event) => setSelectedWorkOrderId(event.target.value)}
              >
                {unassignedOrders.map((order) => (
                  <MenuItem key={order.id} value={order.id}>
                    {order.numero_ot} · {order.vehiculo?.patente || "Sin patente"} · {order.prioridad}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={closeAssignDialog}>Cancelar</Button>
          <Button
            variant="contained"
            onClick={handleAssign}
            disabled={!selectedWorkOrderId || busyOrderId !== null}
          >
            Confirmar asignación
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog open={actionDialog.open} onClose={closeActionDialog} fullWidth maxWidth="sm">
        <DialogTitle>
          {actionDialog.action === "start" && "Iniciar trabajo"}
          {actionDialog.action === "pause" && "Pausar trabajo"}
          {actionDialog.action === "resume" && "Reanudar trabajo"}
          {actionDialog.action === "finish" && "Finalizar trabajo"}
          {actionDialog.order ? ` · ${actionDialog.order.numero_ot}` : ""}
        </DialogTitle>
        <DialogContent>
          <Stack spacing={2} sx={{ mt: 1 }}>
            <Typography color="text.secondary">
              Esta acción actualizará el control operativo y registrará un evento en el historial de la OT.
            </Typography>
            <TextField
              label="Observación (opcional)"
              value={actionComment}
              onChange={(event) => setActionComment(event.target.value)}
              multiline
              minRows={3}
              inputProps={{ maxLength: 1000 }}
              fullWidth
            />
          </Stack>
        </DialogContent>
        <DialogActions>
          <Button onClick={closeActionDialog}>Cancelar</Button>
          <Button variant="contained" onClick={executeAction} disabled={busyOrderId !== null}>
            Confirmar
          </Button>
        </DialogActions>
      </Dialog>
    </Stack>
  );
}
