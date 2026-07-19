import RefreshIcon from "@mui/icons-material/Refresh";
import TuneIcon from "@mui/icons-material/Tune";
import EngineeringIcon from "@mui/icons-material/Engineering";
import RestartAltIcon from "@mui/icons-material/RestartAlt";
import AssignmentTurnedInIcon from "@mui/icons-material/AssignmentTurnedIn";
import BuildCircleIcon from "@mui/icons-material/BuildCircle";
import Inventory2Icon from "@mui/icons-material/Inventory2";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import {
  Alert, Box, Button, Card, CardActionArea, CardContent, Checkbox, Chip,
  CircularProgress, Dialog, DialogActions, DialogContent, DialogTitle,
  Divider, FormControlLabel, Grid, Stack, Typography, List, ListItem, ListItemText,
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
  "available_mechanics", "open", "in_progress", "waiting_parts", "unassigned",
  "low_stock", "out_of_stock", "open_orders", "open_value",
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
  const [mechanicsOpen, setMechanicsOpen] = useState(false);
  const [chileNow, setChileNow] = useState(new Date());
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
  useEffect(() => { const id = setInterval(() => setChileNow(new Date()), 30000); return () => clearInterval(id); }, []);

  const work = summary?.work_orders || {};
  const inv = summary?.inventory || {};
  const buy = summary?.purchasing || {};
  const criticalCount = safeNumber(work.waiting_parts) + safeNumber(work.unassigned) + safeNumber(inv.out_of_stock);

  const widgets = useMemo(() => ([
    { id: "available_mechanics", label: "Mecánicos disponibles", value: availableMechanics.length, detail: "Activos y sin OT en ejecución", icon: <EngineeringIcon />, tone: "success", action: "mechanics" },
    { id: "open", label: "OT abiertas", value: safeNumber(work.open), detail: "Pendientes o en curso", icon: <AssignmentTurnedInIcon />, path: "/ot?estado=abiertas" },
    { id: "in_progress", label: "En ejecución", value: safeNumber(work.in_progress), detail: "Trabajo activo", icon: <BuildCircleIcon />, tone: "info", path: "/ot?estado=en_ejecucion" },
    { id: "waiting_parts", label: "Esperando repuestos", value: safeNumber(work.waiting_parts), detail: "Requieren abastecimiento", icon: <Inventory2Icon />, tone: "warning", path: "/ot?estado=esperando_repuestos" },
    { id: "unassigned", label: "OT sin mecánico", value: safeNumber(work.unassigned), detail: "Asignación pendiente", icon: <WarningAmberIcon />, tone: "error", path: "/operacion-integral#taller" },
    { id: "low_stock", label: "Stock bajo", value: safeNumber(inv.low_stock), detail: "Ítems bajo mínimo", icon: <Inventory2Icon />, tone: "warning", path: "/compras/inventario?stock=bajo" },
    { id: "out_of_stock", label: "Sin stock", value: safeNumber(inv.out_of_stock), detail: "Reposición prioritaria", icon: <WarningAmberIcon />, tone: "error", path: "/compras/inventario?stock=sin_stock" },
    { id: "open_orders", label: "Compras abiertas", value: safeNumber(buy.open_orders), detail: "Órdenes pendientes", icon: <LocalShippingIcon />, tone: "info", path: "/compras/ordenes?estado=abiertas" },
    { id: "open_value", label: "Valor compras abiertas", value: money.format(safeNumber(buy.open_value)), detail: "Compromisos en curso", icon: <LocalShippingIcon />, path: "/compras?filtro=abiertas" },
  ]), [work, inv, buy, availableMechanics]);

  const handleWidgetClick = (widget) => {
    if (widget.action === "mechanics") { setMechanicsOpen(true); return; }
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
              <Stack direction="row" alignItems="center" gap={1}><BuildCircleIcon color="primary" /><Typography variant="h4" fontWeight={850}>Operación integral</Typography></Stack>
              <Typography color="text.secondary" sx={{ mt: 0.75 }}>Centro de operaciones unificado: indicadores, asignación de mecánicos y ejecución.</Typography>
            </Box>
            <Stack direction="row" gap={1} flexWrap="wrap">
              <Chip icon={<WarningAmberIcon />} label={`${criticalCount} alertas críticas`} color={criticalCount > 0 ? "warning" : "success"} variant="outlined" />
              <Button variant="outlined" startIcon={<TuneIcon />} onClick={() => setCustomizeOpen(true)}>Personalizar indicadores</Button>
              <Chip label={`Hora Chile: ${new Intl.DateTimeFormat("es-CL", { dateStyle: "short", timeStyle: "short", timeZone: "America/Santiago" }).format(chileNow)}`} variant="outlined" />
              <Button variant="contained" startIcon={loading ? <CircularProgress size={16} color="inherit" /> : <RefreshIcon />} onClick={load} disabled={loading}>Actualizar</Button>
            </Stack>
          </Stack>
        </CardContent>
      </Card>

      {error && <Alert severity="error">{error}</Alert>}

      <Grid container spacing={2}>
        {widgets.filter((widget) => visibleWidgets.includes(widget.id)).map((widget) => (
          <Grid item xs={12} sm={6} lg={3} key={widget.id}>
            <KpiCard {...widget} onClick={() => handleWidgetClick(widget)} />
          </Grid>
        ))}
      </Grid>

      <Card variant="outlined">
        <CardContent>
          <Typography variant="h6" fontWeight={800}>Resumen operacional</Typography>
          <Typography color="text.secondary">{workOrders.length} OT visibles · {inventoryAlerts.length} alertas de inventario · {purchases.length} compras abiertas.</Typography>
        </CardContent>
      </Card>

      <Divider id="taller"><Chip label="Control de taller integrado" /></Divider>
      <ControlTallerPage />


      <Dialog open={mechanicsOpen} onClose={() => setMechanicsOpen(false)} fullWidth maxWidth="md">
        <DialogTitle>Mecánicos disponibles</DialogTitle>
        <DialogContent dividers>
          <Typography color="text.secondary" sx={{ mb: 2 }}>Personal activo sin una orden de trabajo en ejecución. Desde aquí puedes revisar quién está disponible y pasar directamente a la asignación.</Typography>
          {availableMechanics.length === 0 ? (
            <Alert severity="info">No hay mecánicos disponibles en este momento.</Alert>
          ) : (
            <List disablePadding>
              {availableMechanics.map((mechanic, index) => {
                const name = mechanic.name || mechanic.nombre || mechanic.full_name || mechanic.email || `Mecánico ${mechanic.id || index + 1}`;
                const specialty = mechanic.specialty || mechanic.especialidad || mechanic.role || mechanic.rol || "Mecánico";
                const pending = mechanic.pending_work_orders ?? mechanic.ots_pendientes ?? mechanic.pending ?? 0;
                const availableSince = mechanic.available_since || mechanic.disponible_desde || "Disponible ahora";
                return (
                  <Box key={mechanic.id || `${name}-${index}`}>
                    <ListItem
                      secondaryAction={
                        <Button variant="contained" size="small" onClick={() => { setMechanicsOpen(false); navigate(`/operacion-integral?mecanico=${mechanic.id || ""}#taller`); }}>
                          Asignar OT
                        </Button>
                      }
                    >
                      <ListItemText
                        primary={<Typography fontWeight={800}>{name}</Typography>}
                        secondary={`${specialty} · ${pending} OT pendientes · ${availableSince}`}
                      />
                    </ListItem>
                    {index < availableMechanics.length - 1 && <Divider />}
                  </Box>
                );
              })}
            </List>
          )}
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setMechanicsOpen(false)}>Cerrar</Button>
          <Button variant="outlined" onClick={() => { setMechanicsOpen(false); navigate("/operacion-integral#taller"); }}>Ir al control de taller</Button>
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
