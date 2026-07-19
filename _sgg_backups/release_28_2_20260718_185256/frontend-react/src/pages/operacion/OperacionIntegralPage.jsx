import RefreshIcon from "@mui/icons-material/Refresh";
import TuneIcon from "@mui/icons-material/Tune";
import EngineeringIcon from "@mui/icons-material/Engineering";
import RestartAltIcon from "@mui/icons-material/RestartAlt";
import AssignmentTurnedInIcon from "@mui/icons-material/AssignmentTurnedIn";
import BuildCircleIcon from "@mui/icons-material/BuildCircle";
import Inventory2Icon from "@mui/icons-material/Inventory2";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import VisibilityIcon from "@mui/icons-material/Visibility";
import {
  Alert, Box, Button, Card, CardActionArea, CardContent, Checkbox, Chip,
  CircularProgress, Dialog, DialogActions, DialogContent, DialogTitle,
  Divider, FormControlLabel, Grid, Stack, Typography,
} from "@mui/material";
import { alpha } from "@mui/material/styles";
import { useCallback, useEffect, useMemo, useState } from "react";
import { useNavigate } from "react-router-dom";

import {
  getIntegratedOperationsSummary,
  getIntegratedWorkOrders,
  getInventoryAlerts,
  getOpenPurchases,
} from "../../api/integratedOperationsApi";
import { useAuth } from "../../context/AuthContext";
import ControlTallerPage from "../taller/ControlTallerPage";
import { getAvailableMechanics } from "../../api/workshopControlApi";

const money = new Intl.NumberFormat("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 });
const safeNumber = (value) => Number(value || 0);
const INVALID_NAMES = new Set(["string", "test", "demo", "admin demo"]);
const isValidMechanic = (m) => { const n = String(m?.name || m?.nombre || "").trim().toLowerCase(); return n && !INVALID_NAMES.has(n); };

const DEFAULT_WIDGETS = [
  "in_progress", "unassigned", "waiting_parts",
];

function KpiCard({ label, value, detail, icon, tone = "primary", onClick }) {
  return (
    <Card variant="outlined" sx={{ height: "100%", borderColor: (theme) => alpha(theme.palette[tone]?.main || theme.palette.primary.main, 0.22) }}>
      <CardActionArea onClick={onClick} sx={{ height: "100%" }}>
        <CardContent>
          <Stack direction="row" justifyContent="space-between" gap={1}>
            <Box>
              <Typography variant="body2" color="text.secondary">{label}</Typography>
              <Typography variant="h4" fontWeight={850} sx={{ mt: 0.5 }}>{value}</Typography>
              <Typography variant="caption" color="text.secondary">{detail}</Typography>
              <Typography variant="caption" color="primary.main" sx={{ display: "block", mt: 1, fontWeight: 800 }}>Gestionar ahora →</Typography>
            </Box>
            <Box sx={{ display: "grid", placeItems: "center", width: 42, height: 42, borderRadius: 2, color: `${tone}.main`, bgcolor: (theme) => alpha(theme.palette[tone]?.main || theme.palette.primary.main, 0.12) }}>{icon}</Box>
          </Stack>
        </CardContent>
      </CardActionArea>
    </Card>
  );
}

export default function OperacionIntegralPage() {
  const navigate = useNavigate();
  const { usuario } = useAuth();
  const storageKey = `sgg_operacion_widgets_${usuario?.id || usuario?.correo || "default"}`;
  const [summary, setSummary] = useState({});
  const [workOrders, setWorkOrders] = useState([]);
  const [inventoryAlerts, setInventoryAlerts] = useState([]);
  const [purchases, setPurchases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [customizeOpen, setCustomizeOpen] = useState(false);
  const [availableMechanics, setAvailableMechanics] = useState([]);
  const [workshopOpen, setWorkshopOpen] = useState(false);
  const [visibleWidgets, setVisibleWidgets] = useState(() => {
    try { return JSON.parse(localStorage.getItem(storageKey)) || DEFAULT_WIDGETS; }
    catch { return DEFAULT_WIDGETS; }
  });

  useEffect(() => {
    try { setVisibleWidgets(JSON.parse(localStorage.getItem(storageKey)) || DEFAULT_WIDGETS); }
    catch { setVisibleWidgets(DEFAULT_WIDGETS); }
  }, [storageKey]);

  const load = useCallback(async () => {
    setLoading(true); setError("");
    try {
      const [summaryData, workOrderData, alertData, purchaseData, mechanicsData] = await Promise.all([
        getIntegratedOperationsSummary(),
        getIntegratedWorkOrders(),
        getInventoryAlerts(),
        getOpenPurchases(),
        getAvailableMechanics().catch(() => []),
      ]);
      setSummary(summaryData || {});
      setWorkOrders(Array.isArray(workOrderData) ? workOrderData : []);
      setInventoryAlerts(Array.isArray(alertData) ? alertData : []);
      setPurchases(Array.isArray(purchaseData) ? purchaseData : []);
      setAvailableMechanics(Array.isArray(mechanicsData) ? mechanicsData.filter(isValidMechanic) : []);
    } catch (requestError) {
      setError(requestError?.response?.data?.detail || "No fue posible cargar la operación integral.");
    } finally { setLoading(false); }
  }, []);

  useEffect(() => { load(); }, [load]);

  const work = useMemo(() => summary?.work_orders || {}, [summary]);
  const inv = useMemo(() => summary?.inventory || {}, [summary]);
  const buy = useMemo(() => summary?.purchasing || {}, [summary]);
  const criticalCount = safeNumber(work.waiting_parts) + safeNumber(work.unassigned) + safeNumber(inv.out_of_stock);

  const widgets = useMemo(() => ([
    { id: "available_mechanics", label: "Mecánicos disponibles", value: availableMechanics.length, detail: "Activos y sin OT en ejecución", icon: <EngineeringIcon />, tone: "success", action: "workshop" },
    { id: "open", label: "OT abiertas", value: safeNumber(work.open), detail: "Pendientes o en curso", icon: <AssignmentTurnedInIcon />, action: "workshop" },
    { id: "in_progress", label: "En ejecución", value: safeNumber(work.in_progress), detail: "Trabajo activo", icon: <BuildCircleIcon />, tone: "info", action: "workshop" },
    { id: "waiting_parts", label: "Esperando repuestos", value: safeNumber(work.waiting_parts), detail: "Requieren abastecimiento", icon: <Inventory2Icon />, tone: "warning", action: "workshop" },
    { id: "unassigned", label: "OT sin mecánico", value: safeNumber(work.unassigned), detail: "Asignación pendiente", icon: <WarningAmberIcon />, tone: "error", action: "workshop" },
    { id: "low_stock", label: "Stock bajo", value: safeNumber(inv.low_stock), detail: "Ítems bajo mínimo", icon: <Inventory2Icon />, tone: "warning", path: "/compras/inventario?stock=bajo" },
    { id: "out_of_stock", label: "Sin stock", value: safeNumber(inv.out_of_stock), detail: "Reposición prioritaria", icon: <WarningAmberIcon />, tone: "error", path: "/compras/inventario?stock=sin_stock" },
    { id: "open_orders", label: "Compras abiertas", value: safeNumber(buy.open_orders), detail: "Órdenes pendientes", icon: <LocalShippingIcon />, tone: "info", path: "/compras/ordenes?estado=abiertas" },
    { id: "open_value", label: "Valor compras abiertas", value: money.format(safeNumber(buy.open_value)), detail: "Compromisos en curso", icon: <LocalShippingIcon />, path: "/compras?filtro=abiertas" },
  ]), [work, inv, buy, availableMechanics]);

  const handleWidgetClick = (widget) => {
    if (widget.action === "workshop") { setWorkshopOpen(true); return; }
    navigate(widget.path);
  };

  const toggleWidget = (id) => setVisibleWidgets((current) => current.includes(id) ? current.filter((item) => item !== id) : [...current, id]);
  const saveWidgets = () => { localStorage.setItem(storageKey, JSON.stringify(visibleWidgets)); setCustomizeOpen(false); };
  const resetWidgets = () => { setVisibleWidgets(DEFAULT_WIDGETS); localStorage.removeItem(storageKey); };

  return (
    <Stack spacing={3}>
      <Card variant="outlined">
        <CardContent sx={{ p: { xs: 2.25, md: 3 } }}>
          <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" alignItems={{ xs: "flex-start", md: "center" }} gap={2}>
            <Box>
              <Stack direction="row" alignItems="center" gap={1}><BuildCircleIcon color="primary" /><Typography variant="h4" fontWeight={850}>Inicio del Supervisor</Typography></Stack>
              <Typography color="text.secondary" sx={{ mt: 0.75 }}>Crea, controla y revisa el trabajo del taller.</Typography>
            </Box>
            <Stack direction={{ xs: "column", sm: "row" }} gap={1} sx={{ width: { xs: "100%", md: "auto" } }}>
              <Button variant="contained" onClick={() => navigate("/ot/nueva")}>+ Crear OT</Button>
              <Button variant="outlined" startIcon={<VisibilityIcon />} onClick={() => navigate("/ot?estado=En%20reparación")}>Ver OT en ejecución</Button>
            </Stack>
          </Stack>
        </CardContent>
      </Card>

      {error && <Alert severity="error">{error}</Alert>}

      <Stack direction={{ xs: "column", sm: "row" }} gap={1} alignItems={{ sm: "center" }}>
        <Chip icon={<WarningAmberIcon />} label={`${criticalCount} alertas que requieren atención`} color={criticalCount > 0 ? "warning" : "success"} variant="outlined" />
        <Button size="small" startIcon={loading ? <CircularProgress size={16} /> : <RefreshIcon />} onClick={load} disabled={loading}>Actualizar</Button>
      </Stack>

      <Grid container spacing={2}>
        {widgets.filter((widget) => visibleWidgets.includes(widget.id)).map((widget) => (
          <Grid item xs={12} sm={6} lg={3} key={widget.id}>
            <KpiCard {...widget} onClick={() => handleWidgetClick(widget)} />
          </Grid>
        ))}
      </Grid>

      <Card variant="outlined">
        <CardContent>
          <Typography variant="h6" fontWeight={800}>OT activas</Typography>
          <Stack spacing={1.25} mt={1.5}>
            {workOrders.filter((order) => !["Terminada", "Entregada", "Cancelada"].includes(order.estado)).slice(0, 6).map((order) => (
              <Card key={order.id} variant="outlined" sx={{ boxShadow: "none" }}>
                <CardActionArea onClick={() => navigate(`/ot/${order.id}`)}>
                  <CardContent sx={{ py: 1.5 }}>
                    <Stack direction={{ xs: "column", sm: "row" }} justifyContent="space-between" gap={1}>
                      <Box><Typography fontWeight={850}>{order.numero_ot}</Typography><Typography color="text.secondary">{order.vehiculo?.patente || "Equipo"} · {order.cliente?.nombre || "Cliente"}</Typography></Box>
                      <Stack direction="row" gap={1} alignItems="center"><Chip size="small" label={order.estado} /><Typography variant="body2">{order.mecanico?.nombre || "Sin Técnico"}</Typography></Stack>
                    </Stack>
                  </CardContent>
                </CardActionArea>
              </Card>
            ))}
            {!workOrders.length && <Alert severity="info">No existen OT activas.</Alert>}
          </Stack>
        </CardContent>
      </Card>

      <Divider id="taller"><Chip label="Control de taller integrado" /></Divider>
      <ControlTallerPage embedded />

      <Dialog open={workshopOpen} onClose={() => setWorkshopOpen(false)} fullWidth maxWidth="xl">
        <DialogTitle>Gestión operativa del taller</DialogTitle>
        <DialogContent dividers>
          <Alert severity="info" sx={{ mb: 2 }}>
            Asigna o reemplaza mecánicos y gestiona el inicio, pausa, reanudación y término de las OT según su estado.
          </Alert>
          {workshopOpen && <ControlTallerPage embedded />}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => { setWorkshopOpen(false); load(); }}>Cerrar y actualizar</Button>
          <Button variant="outlined" onClick={() => { setWorkshopOpen(false); navigate("/ot"); }}>Ver todas las OT</Button>
        </DialogActions>
      </Dialog>

      <Dialog open={customizeOpen} onClose={() => setCustomizeOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>Personalizar indicadores</DialogTitle>
        <DialogContent dividers>
          <Typography color="text.secondary" sx={{ mb: 1.5 }}>La selección se guarda de forma independiente para cada usuario.</Typography>
          <Grid container spacing={1}>
            {widgets.map((widget) => (
              <Grid item xs={12} sm={6} key={widget.id}>
                <FormControlLabel control={<Checkbox checked={visibleWidgets.includes(widget.id)} onChange={() => toggleWidget(widget.id)} />} label={widget.label} />
              </Grid>
            ))}
          </Grid>
        </DialogContent>
        <DialogActions>
          <Button startIcon={<RestartAltIcon />} onClick={resetWidgets}>Restaurar</Button>
          <Box sx={{ flex: 1 }} />
          <Button onClick={() => setCustomizeOpen(false)}>Cancelar</Button>
          <Button variant="contained" onClick={saveWidgets}>Guardar</Button>
        </DialogActions>
      </Dialog>
    </Stack>
  );
}
