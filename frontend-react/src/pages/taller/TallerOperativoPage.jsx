import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  LinearProgress,
  Stack,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import EngineeringIcon from "@mui/icons-material/Engineering";
import AssignmentLateIcon from "@mui/icons-material/AssignmentLate";
import ScheduleIcon from "@mui/icons-material/Schedule";
import PersonOffIcon from "@mui/icons-material/PersonOff";
import { useNavigate } from "react-router-dom";

import { useAuth } from "../../context/AuthContext";
import { listarMecanicos, listarOrdenesTrabajo } from "../../api/workOrdersApi";

const TERMINAL_STATES = new Set(["Entregada", "Cancelada", "Cerrada"]);
const WAITING_STATES = new Set(["Recepcionada", "Pendiente", "Diagnóstico"]);

function normalizeRole(user) {
  return String(user?.rol?.nombre || user?.role?.name || user?.rol || "")
    .trim()
    .toLowerCase();
}

function dateValue(value) {
  const parsed = value ? new Date(value) : null;
  return parsed && !Number.isNaN(parsed.getTime()) ? parsed : null;
}

function priorityColor(priority) {
  const value = String(priority || "").toLowerCase();
  if (value.includes("urg") || value.includes("crit")) return "error";
  if (value.includes("alta")) return "warning";
  if (value.includes("baja")) return "success";
  return "default";
}

export default function TallerOperativoPage() {
  const navigate = useNavigate();
  const { usuario } = useAuth();
  const [orders, setOrders] = useState([]);
  const [mechanics, setMechanics] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const [ordersResult, mechanicsResult] = await Promise.allSettled([
        listarOrdenesTrabajo(),
        listarMecanicos(),
      ]);
      if (ordersResult.status === "rejected") throw ordersResult.reason;
      setOrders(Array.isArray(ordersResult.value) ? ordersResult.value : []);
      setMechanics(
        mechanicsResult.status === "fulfilled" && Array.isArray(mechanicsResult.value)
          ? mechanicsResult.value
          : [],
      );
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail
          || "No fue posible cargar el tablero operacional del taller.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const role = normalizeRole(usuario);
  const isMechanic = role.includes("mec") || role.includes("tecn");
  const currentUserId = Number(usuario?.id || 0);

  const visibleOrders = useMemo(() => {
    if (!isMechanic || !currentUserId) return orders;
    return orders.filter((order) => Number(order?.mecanico?.id || order?.mecanico_id) === currentUserId);
  }, [currentUserId, isMechanic, orders]);

  const active = useMemo(
    () => visibleOrders.filter((order) => !TERMINAL_STATES.has(order?.estado)),
    [visibleOrders],
  );

  const waitingDiagnosis = active.filter((order) => WAITING_STATES.has(order?.estado));
  const unassigned = active.filter((order) => !(order?.mecanico?.id || order?.mecanico_id));
  const today = new Date();
  const overdue = active.filter((order) => {
    const promised = dateValue(order?.fecha_compromiso || order?.fecha_entrega_estimada);
    return promised && promised < today;
  });
  const dueSoon = active.filter((order) => {
    const promised = dateValue(order?.fecha_compromiso || order?.fecha_entrega_estimada);
    if (!promised) return false;
    const diff = promised.getTime() - today.getTime();
    return diff >= 0 && diff <= 48 * 60 * 60 * 1000;
  });

  const mechanicLoad = useMemo(() => {
    const map = new Map();
    mechanics.forEach((mechanic) => {
      map.set(Number(mechanic.id), {
        id: Number(mechanic.id),
        name: mechanic.nombre || mechanic.name || `Mecánico ${mechanic.id}`,
        count: 0,
      });
    });
    active.forEach((order) => {
      const id = Number(order?.mecanico?.id || order?.mecanico_id || 0);
      if (!id) return;
      if (!map.has(id)) {
        map.set(id, {
          id,
          name: order?.mecanico?.nombre || `Mecánico ${id}`,
          count: 0,
        });
      }
      map.get(id).count += 1;
    });
    return [...map.values()].sort((a, b) => b.count - a.count);
  }, [active, mechanics]);

  const maxLoad = Math.max(1, ...mechanicLoad.map((item) => item.count));

  if (loading) {
    return (
      <Stack sx={{ minHeight: 360, alignItems: "center", justifyContent: "center" }}>
        <CircularProgress />
      </Stack>
    );
  }

  return (
    <Stack spacing={3}>
      <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" gap={2}>
        <Box>
          <Typography variant="h4" fontWeight={900}>
            {isMechanic ? "Mi operación" : "Tablero operacional del taller"}
          </Typography>
          <Typography color="text.secondary">
            {isMechanic
              ? "Tus órdenes activas, prioridades y próximos compromisos."
              : "Carga de trabajo, asignación y alertas para dirigir la operación diaria."}
          </Typography>
        </Box>
        <Button startIcon={<RefreshIcon />} onClick={load}>Actualizar</Button>
      </Stack>

      {error && <Alert severity="error">{error}</Alert>}

      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(2, 1fr)", xl: "repeat(4, 1fr)" }, gap: 2 }}>
        {[
          ["OT activas", active.length, <EngineeringIcon />, "primary"],
          ["Esperando diagnóstico", waitingDiagnosis.length, <ScheduleIcon />, "info"],
          ["Sin asignar", unassigned.length, <PersonOffIcon />, "warning"],
          ["Atrasadas", overdue.length, <AssignmentLateIcon />, "error"],
        ].map(([label, value, icon, color]) => (
          <Card key={label} variant="outlined">
            <CardContent>
              <Stack direction="row" justifyContent="space-between" alignItems="center">
                <Box>
                  <Typography color="text.secondary">{label}</Typography>
                  <Typography variant="h3" fontWeight={900}>{value}</Typography>
                </Box>
                <Box sx={{ color: `${color}.main` }}>{icon}</Box>
              </Stack>
            </CardContent>
          </Card>
        ))}
      </Box>

      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", xl: "2fr 1fr" }, gap: 2 }}>
        <Card variant="outlined">
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center" mb={2}>
              <Typography variant="h6" fontWeight={800}>Prioridades operativas</Typography>
              <Chip label={`${dueSoon.length} próximas a entrega`} color={dueSoon.length ? "warning" : "default"} />
            </Stack>
            <Divider sx={{ mb: 2 }} />
            <Stack spacing={1.25}>
              {active
                .slice()
                .sort((a, b) => {
                  const aDate = dateValue(a?.fecha_compromiso || a?.fecha_entrega_estimada)?.getTime() || Infinity;
                  const bDate = dateValue(b?.fecha_compromiso || b?.fecha_entrega_estimada)?.getTime() || Infinity;
                  return aDate - bDate;
                })
                .slice(0, 12)
                .map((order) => (
                  <Stack
                    key={order.id}
                    direction={{ xs: "column", md: "row" }}
                    justifyContent="space-between"
                    gap={1}
                    sx={{ p: 1.5, border: "1px solid", borderColor: "divider", borderRadius: 2, cursor: "pointer" }}
                    onClick={() => navigate(`/ot/${order.id}`)}
                  >
                    <Box>
                      <Typography fontWeight={800}>{order.numero_ot || `OT ${order.id}`}</Typography>
                      <Typography variant="body2" color="text.secondary">
                        {order?.vehiculo?.patente || "Sin patente"} · {order?.cliente?.nombre || "Sin cliente"}
                      </Typography>
                    </Box>
                    <Stack direction="row" gap={1} flexWrap="wrap" alignItems="center">
                      <Chip size="small" label={order.estado || "Sin estado"} />
                      <Chip size="small" color={priorityColor(order.prioridad)} label={order.prioridad || "Normal"} />
                      <Typography variant="body2" color="text.secondary">
                        {order?.mecanico?.nombre || "Sin asignar"}
                      </Typography>
                    </Stack>
                  </Stack>
                ))}
              {!active.length && <Alert severity="success">No hay órdenes activas pendientes.</Alert>}
            </Stack>
          </CardContent>
        </Card>

        <Card variant="outlined">
          <CardContent>
            <Typography variant="h6" fontWeight={800}>Carga por mecánico</Typography>
            <Divider sx={{ my: 2 }} />
            <Stack spacing={2}>
              {mechanicLoad.slice(0, 10).map((item) => (
                <Box key={item.id}>
                  <Stack direction="row" justifyContent="space-between" mb={0.5}>
                    <Typography variant="body2" fontWeight={700}>{item.name}</Typography>
                    <Typography variant="body2">{item.count} OT</Typography>
                  </Stack>
                  <LinearProgress variant="determinate" value={(item.count / maxLoad) * 100} />
                </Box>
              ))}
              {!mechanicLoad.length && (
                <Typography color="text.secondary">No hay carga asignada todavía.</Typography>
              )}
            </Stack>
          </CardContent>
        </Card>
      </Box>
    </Stack>
  );
}
