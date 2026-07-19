import RefreshIcon from "@mui/icons-material/Refresh";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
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
import { useCallback, useEffect, useState } from "react";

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

function KpiCard({ label, value, detail }) {
  return (
    <Card variant="outlined" sx={{ height: "100%" }}>
      <CardContent>
        <Typography variant="body2" color="text.secondary">
          {label}
        </Typography>
        <Typography variant="h4" fontWeight={800} sx={{ mt: 0.5 }}>
          {value}
        </Typography>
        {detail && (
          <Typography variant="caption" color="text.secondary">
            {detail}
          </Typography>
        )}
      </CardContent>
    </Card>
  );
}

export default function OperacionIntegralPage() {
  const [summary, setSummary] = useState(null);
  const [workOrders, setWorkOrders] = useState([]);
  const [inventoryAlerts, setInventoryAlerts] = useState([]);
  const [purchases, setPurchases] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [summaryData, workOrderData, alertData, purchaseData] =
        await Promise.all([
          getIntegratedOperationsSummary(),
          getIntegratedWorkOrders(),
          getInventoryAlerts(),
          getOpenPurchases(),
        ]);
      setSummary(summaryData);
      setWorkOrders(workOrderData || []);
      setInventoryAlerts(alertData || []);
      setPurchases(purchaseData || []);
      setError("");
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          "No fue posible cargar la operación integral.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <Stack spacing={2.5}>
      <Stack
        direction={{ xs: "column", sm: "row" }}
        justifyContent="space-between"
        alignItems={{ xs: "flex-start", sm: "center" }}
        gap={1}
      >
        <Box>
          <Typography variant="h4" fontWeight={800}>
            Operación integral
          </Typography>
          <Typography color="text.secondary">
            Órdenes de trabajo, inventario y compras en una sola vista.
          </Typography>
        </Box>
        <Button
          variant="contained"
          startIcon={loading ? <CircularProgress size={16} /> : <RefreshIcon />}
          onClick={load}
          disabled={loading}
        >
          Actualizar
        </Button>
      </Stack>

      {error && <Alert severity="error">{error}</Alert>}

      {summary && (
        <Grid container spacing={2}>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="OT abiertas" value={summary.work_orders.open} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="En ejecución" value={summary.work_orders.in_progress} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="Esperando repuestos" value={summary.work_orders.waiting_parts} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="OT sin mecánico" value={summary.work_orders.unassigned} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="Stock bajo" value={summary.inventory.low_stock} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="Sin stock" value={summary.inventory.out_of_stock} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard label="Compras abiertas" value={summary.purchasing.open_orders} />
          </Grid>
          <Grid item xs={12} sm={6} lg={3}>
            <KpiCard
              label="Valor compras abiertas"
              value={money.format(summary.purchasing.open_value || 0)}
            />
          </Grid>
        </Grid>
      )}

      <Grid container spacing={2}>
        <Grid item xs={12} lg={7}>
          <Card variant="outlined">
            <CardContent>
              <Typography variant="h6" fontWeight={700} gutterBottom>
                Órdenes de trabajo recientes
              </Typography>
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
                      <TableRow key={order.id} hover>
                        <TableCell>{order.number}</TableCell>
                        <TableCell><Chip size="small" label={order.status || "Sin estado"} /></TableCell>
                        <TableCell>{order.priority || "Normal"}</TableCell>
                        <TableCell>{order.mechanic_id ?? "Sin asignar"}</TableCell>
                        <TableCell align="right">{money.format(order.total || 0)}</TableCell>
                      </TableRow>
                    ))}
                    {!loading && workOrders.length === 0 && (
                      <TableRow><TableCell colSpan={5}>No hay órdenes para mostrar.</TableCell></TableRow>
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
                <Typography variant="h6" fontWeight={700} gutterBottom>
                  Alertas de inventario
                </Typography>
                <Stack spacing={1}>
                  {inventoryAlerts.slice(0, 8).map((part) => (
                    <Box key={part.id} display="flex" justifyContent="space-between" gap={2}>
                      <Box minWidth={0}>
                        <Typography noWrap fontWeight={600}>{part.code} · {part.name}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          Stock {part.stock} / mínimo {part.minimum_stock}
                        </Typography>
                      </Box>
                      <Chip size="small" color={part.stock <= 0 ? "error" : "warning"} label={`Comprar ${part.suggested_purchase}`} />
                    </Box>
                  ))}
                  {!loading && inventoryAlerts.length === 0 && (
                    <Typography color="text.secondary">Sin alertas de inventario.</Typography>
                  )}
                </Stack>
              </CardContent>
            </Card>

            <Card variant="outlined">
              <CardContent>
                <Typography variant="h6" fontWeight={700} gutterBottom>
                  Compras pendientes
                </Typography>
                <Stack spacing={1}>
                  {purchases.slice(0, 8).map((purchase) => (
                    <Box key={purchase.id} display="flex" justifyContent="space-between" gap={2}>
                      <Box>
                        <Typography fontWeight={600}>{purchase.number}</Typography>
                        <Typography variant="caption" color="text.secondary">
                          {purchase.supplier || "Proveedor no disponible"} · {purchase.pending_items} pendientes
                        </Typography>
                      </Box>
                      <Chip size="small" label={purchase.status} />
                    </Box>
                  ))}
                  {!loading && purchases.length === 0 && (
                    <Typography color="text.secondary">Sin compras pendientes.</Typography>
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
