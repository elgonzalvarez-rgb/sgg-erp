import RefreshIcon from "@mui/icons-material/Refresh";
import AddCircleOutlinedIcon from "@mui/icons-material/AddCircleOutlined";
import AssignmentTurnedInIcon from "@mui/icons-material/AssignmentTurnedIn";
import BuildCircleIcon from "@mui/icons-material/BuildCircle";
import Inventory2Icon from "@mui/icons-material/Inventory2";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import ScheduleIcon from "@mui/icons-material/Schedule";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import {
  Alert,
  Box,
  Button,
  Card,
  CardActionArea,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  Grid,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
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

const money = new Intl.NumberFormat("es-CL", {
  style: "currency",
  currency: "CLP",
  maximumFractionDigits: 0,
});

const safeNumber = (value) => Number(value || 0);

const statusColor = (status = "") => {
  const normalized = String(status).toLowerCase();
  if (normalized.includes("termin") || normalized.includes("cerr")) return "success";
  if (normalized.includes("ejec") || normalized.includes("proceso")) return "info";
  if (normalized.includes("esper") || normalized.includes("pend")) return "warning";
  if (normalized.includes("anul") || normalized.includes("rech")) return "error";
  return "default";
};

function KpiCard({ label, value, detail, icon, tone = "primary", onClick }) {
  return (
    <Card
      variant="outlined"
      sx={{
        height: "100%",
        overflow: "hidden",
        borderColor: (theme) => alpha(theme.palette[tone]?.main || theme.palette.primary.main, 0.22),
        background: (theme) =>
          `linear-gradient(145deg, ${alpha(theme.palette[tone]?.main || theme.palette.primary.main, 0.13)} 0%, ${alpha(theme.palette.background.paper, 0.96)} 52%)`,
      }}
    >
      <CardActionArea onClick={onClick} sx={{ height: "100%" }}>
        <CardContent>
          <Stack direction="row" justifyContent="space-between" alignItems="flex-start" gap={1}>
            <Box>
              <Typography variant="body2" color="text.secondary">
                {label}
              </Typography>
              <Typography variant="h4" fontWeight={850} sx={{ mt: 0.5 }}>
                {value}
              </Typography>
            </Box>
            <Box
              sx={{
                display: "grid",
                placeItems: "center",
                width: 42,
                height: 42,
                borderRadius: 2,
                color: `${tone}.main`,
                bgcolor: (theme) => alpha(theme.palette[tone]?.main || theme.palette.primary.main, 0.12),
              }}
            >
              {icon}
            </Box>
          </Stack>
          {detail && (
            <Typography variant="caption" color="text.secondary">
              {detail}
            </Typography>
          )}
        </CardContent>
      </CardActionArea>
    </Card>
  );
}

export default function OperacionIntegralPage() {
  const navigate = useNavigate();
  const [summary, setSummary] = useState(null);
  const [workOrders, setWorkOrders] = useState([]);
  const [inventoryAlerts, setInventoryAlerts] = useState([]);
  const [purchases, setPurchases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [summaryData, workOrderData, alertData, purchaseData] = await Promise.all([
        getIntegratedOperationsSummary(),
        getIntegratedWorkOrders(),
        getInventoryAlerts(),
        getOpenPurchases(),
      ]);
      setSummary(summaryData && typeof summaryData === "object" ? summaryData : {});
      setWorkOrders(Array.isArray(workOrderData) ? workOrderData : []);
      setInventoryAlerts(Array.isArray(alertData) ? alertData : []);
      setPurchases(Array.isArray(purchaseData) ? purchaseData : []);
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          "No fue posible cargar la operación integral. Revisa la conexión con el backend.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const workOrderSummary = summary?.work_orders || {};
  const inventorySummary = summary?.inventory || {};
  const purchasingSummary = summary?.purchasing || {};

  const criticalCount = useMemo(
    () => safeNumber(workOrderSummary.waiting_parts) + safeNumber(workOrderSummary.unassigned) + safeNumber(inventorySummary.out_of_stock),
    [inventorySummary.out_of_stock, workOrderSummary.unassigned, workOrderSummary.waiting_parts],
  );

  const quickActions = [
    { label: "Nueva OT", icon: <AddCircleOutlinedIcon />, path: "/ot/nueva" },
    { label: "Recepción", icon: <LocalShippingIcon />, path: "/recepcion" },
    { label: "Programación", icon: <ScheduleIcon />, path: "/agenda" },
    { label: "Ver inventario", icon: <Inventory2Icon />, path: "/inventario" },
  ];

  return (
    <Stack spacing={2.5}>
      <Card
        variant="outlined"
        sx={{
          overflow: "hidden",
          borderColor: (theme) => alpha(theme.palette.primary.main, 0.28),
          background: (theme) =>
            `linear-gradient(115deg, ${alpha(theme.palette.primary.dark, 0.42)} 0%, ${alpha(theme.palette.background.paper, 0.96)} 58%, ${alpha(theme.palette.primary.main, 0.10)} 100%)`,
        }}
      >
        <CardContent sx={{ p: { xs: 2.25, md: 3 } }}>
          <Stack
            direction={{ xs: "column", md: "row" }}
            justifyContent="space-between"
            alignItems={{ xs: "flex-start", md: "center" }}
            gap={2}
          >
            <Box>
              <Stack direction="row" alignItems="center" gap={1}>
                <BuildCircleIcon color="primary" />
                <Typography variant="h4" fontWeight={850}>
                  Operación integral
                </Typography>
              </Stack>
              <Typography color="text.secondary" sx={{ mt: 0.75 }}>
                Centro de mando del taller: OT, inventario, compras y prioridades del día.
              </Typography>
            </Box>
            <Stack direction="row" gap={1} flexWrap="wrap">
              <Chip
                icon={<WarningAmberIcon />}
                label={`${criticalCount} alertas críticas`}
                color={criticalCount > 0 ? "warning" : "success"}
                variant="outlined"
              />
              <Button
                variant="contained"
                startIcon={loading ? <CircularProgress size={16} color="inherit" /> : <RefreshIcon />}
                onClick={load}
                disabled={loading}
              >
                Actualizar
              </Button>
            </Stack>
          </Stack>

          <Divider sx={{ my: 2 }} />

          <Stack direction={{ xs: "column", sm: "row" }} gap={1} flexWrap="wrap">
            {quickActions.map((action) => (
              <Button
                key={action.label}
                variant="outlined"
                startIcon={action.icon}
                onClick={() => navigate(action.path)}
              >
                {action.label}
              </Button>
            ))}
          </Stack>
        </CardContent>
      </Card>

      {error && <Alert severity="error">{error}</Alert>}

      <Grid container spacing={2}>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="OT abiertas" value={safeNumber(workOrderSummary.open)} detail="Pendientes o en curso" icon={<AssignmentTurnedInIcon />} onClick={() => navigate("/ot")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="En ejecución" value={safeNumber(workOrderSummary.in_progress)} detail="Trabajo activo en taller" icon={<BuildCircleIcon />} tone="info" onClick={() => navigate("/control-taller")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="Esperando repuestos" value={safeNumber(workOrderSummary.waiting_parts)} detail="Requieren gestión de abastecimiento" icon={<Inventory2Icon />} tone="warning" onClick={() => navigate("/inventario")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="OT sin mecánico" value={safeNumber(workOrderSummary.unassigned)} detail="Requieren asignación" icon={<WarningAmberIcon />} tone="error" onClick={() => navigate("/agenda")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="Stock bajo" value={safeNumber(inventorySummary.low_stock)} detail="Ítems bajo mínimo" icon={<Inventory2Icon />} tone="warning" onClick={() => navigate("/inventario")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="Sin stock" value={safeNumber(inventorySummary.out_of_stock)} detail="Reposición prioritaria" icon={<WarningAmberIcon />} tone="error" onClick={() => navigate("/inventario")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="Compras abiertas" value={safeNumber(purchasingSummary.open_orders)} detail="Órdenes pendientes" icon={<LocalShippingIcon />} tone="info" onClick={() => navigate("/compras/ordenes")} />
        </Grid>
        <Grid item xs={12} sm={6} lg={3}>
          <KpiCard label="Valor compras abiertas" value={money.format(safeNumber(purchasingSummary.open_value))} detail="Compromisos en curso" icon={<LocalShippingIcon />} onClick={() => navigate("/compras")} />
        </Grid>
      </Grid>

      <Grid container spacing={2}>
        <Grid item xs={12} lg={7}>
          <Card variant="outlined" sx={{ height: "100%" }}>
            <CardContent>
              <Stack direction="row" justifyContent="space-between" alignItems="center" gap={1} sx={{ mb: 1 }}>
                <Box>
                  <Typography variant="h6" fontWeight={750}>
                    Órdenes de trabajo recientes
                  </Typography>
                  <Typography variant="caption" color="text.secondary">
                    Prioridades y asignaciones activas
                  </Typography>
                </Box>
                <Button size="small" onClick={() => navigate("/ot")}>Ver todas</Button>
              </Stack>
              <TableContainer>
                <Table size="small">
                  <TableHead>
                    <TableRow>
                      <TableCell>OT</TableCell>
                      <TableCell>Estado</TableCell>
                      <TableCell>Prioridad</TableCell>
                      <TableCell>Mecánico</TableCell>
                      <TableCell align="right">Total</TableCell>
                    </TableRow>
                  </TableHead>
                  <TableBody>
                    {workOrders.slice(0, 12).map((order) => (
                      <TableRow
                        key={order.id}
                        hover
                        sx={{ cursor: "pointer" }}
                        onClick={() => navigate(`/ot/${order.id}`)}
                      >
                        <TableCell>{order.number || `OT-${order.id}`}</TableCell>
                        <TableCell>
                          <Chip size="small" color={statusColor(order.status)} label={order.status || "Sin estado"} />
                        </TableCell>
                        <TableCell>{order.priority || "Normal"}</TableCell>
                        <TableCell>{order.mechanic_name || order.mechanic_id || "Sin asignar"}</TableCell>
                        <TableCell align="right">{money.format(safeNumber(order.total))}</TableCell>
                      </TableRow>
                    ))}
                    {!loading && workOrders.length === 0 && (
                      <TableRow>
                        <TableCell colSpan={5}>No hay órdenes para mostrar.</TableCell>
                      </TableRow>
                    )}
                  </TableBody>
                </Table>
              </TableContainer>
            </CardContent>
          </Card>
        </Grid>

        <Grid item xs={12} lg={5}>
          <Stack spacing={2}>
            <Card variant="outlined">
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 1.25 }}>
                  <Typography variant="h6" fontWeight={750}>Alertas de inventario</Typography>
                  <Button size="small" onClick={() => navigate("/inventario")}>Gestionar</Button>
                </Stack>
                <Stack spacing={1.2}>
                  {inventoryAlerts.slice(0, 8).map((part) => (
                    <Box key={part.id} display="flex" justifyContent="space-between" gap={2}>
                      <Box minWidth={0}>
                        <Typography noWrap fontWeight={650}>{part.code} · {part.name}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          Stock {safeNumber(part.stock)} / mínimo {safeNumber(part.minimum_stock)}
                        </Typography>
                      </Box>
                      <Chip
                        size="small"
                        color={safeNumber(part.stock) <= 0 ? "error" : "warning"}
                        label={`Comprar ${safeNumber(part.suggested_purchase)}`}
                      />
                    </Box>
                  ))}
                  {!loading && inventoryAlerts.length === 0 && (
                    <Alert severity="success" variant="outlined">Sin alertas de inventario.</Alert>
                  )}
                </Stack>
              </CardContent>
            </Card>

            <Card variant="outlined">
              <CardContent>
                <Stack direction="row" justifyContent="space-between" alignItems="center" sx={{ mb: 1.25 }}>
                  <Typography variant="h6" fontWeight={750}>Compras pendientes</Typography>
                  <Button size="small" onClick={() => navigate("/compras")}>Ver compras</Button>
                </Stack>
                <Stack spacing={1.2}>
                  {purchases.slice(0, 8).map((purchase) => (
                    <Box key={purchase.id} display="flex" justifyContent="space-between" gap={2}>
                      <Box minWidth={0}>
                        <Typography noWrap fontWeight={650}>{purchase.number || `OC-${purchase.id}`}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          {purchase.supplier || "Proveedor no disponible"} · {safeNumber(purchase.pending_items)} pendientes
                        </Typography>
                      </Box>
                      <Chip size="small" color={statusColor(purchase.status)} label={purchase.status || "Pendiente"} />
                    </Box>
                  ))}
                  {!loading && purchases.length === 0 && (
                    <Alert severity="success" variant="outlined">Sin compras pendientes.</Alert>
                  )}
                </Stack>
              </CardContent>
            </Card>
          </Stack>
        </Grid>
      </Grid>
    </Stack>
  );
}
