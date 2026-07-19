import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Snackbar,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import VisibilityIcon from "@mui/icons-material/Visibility";
import { useNavigate } from "react-router-dom";
import { listarMecanicos, listarOrdenesTrabajo } from "../../api/workOrdersApi";

const ESTADOS = [
  "Recepción",
  "Diagnóstico",
  "Cotización",
  "Esperando aprobación",
  "En reparación",
  "Esperando repuestos",
  "Pausada",
  "Control de calidad",
  "Terminada",
  "Entregada",
  "Cancelada",
];
const PRIORIDADES = ["Normal", "Media", "Alta", "Crítica"];

function colorEstado(estado) {
  if (["Entregada", "Terminada"].includes(estado)) return "success";
  if (["Cancelada"].includes(estado)) return "error";
  if (["Esperando repuestos", "Esperando aprobación", "Pausada"].includes(estado)) return "warning";
  return "info";
}

function mensajeError(error, fallback) {
  return error?.response?.data?.error?.message || error?.response?.data?.detail || fallback;
}

export default function OrdenesPage() {
  const navigate = useNavigate();
  const [ordenes, setOrdenes] = useState([]);
  const [mecanicos, setMecanicos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filters, setFilters] = useState({ q: "", status: "", priority: "", mechanic_id: "" });
  const [notice, setNotice] = useState({ open: false, severity: "error", message: "" });

  const params = useMemo(() => {
    const result = { limit: 100 };
    if (filters.q.trim()) result.q = filters.q.trim();
    if (filters.status) result.status = filters.status;
    if (filters.priority) result.priority = filters.priority;
    if (filters.mechanic_id) result.mechanic_id = Number(filters.mechanic_id);
    return result;
  }, [filters]);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [ordersData, mechanicsData] = await Promise.all([
        listarOrdenesTrabajo(params),
        listarMecanicos(),
      ]);
      setOrdenes(Array.isArray(ordersData) ? ordersData : []);
      setMecanicos(Array.isArray(mechanicsData) ? mechanicsData : []);
    } catch (error) {
      setNotice({ open: true, severity: "error", message: mensajeError(error, "No fue posible cargar las órdenes de trabajo.") });
    } finally {
      setLoading(false);
    }
  }, [params]);

  useEffect(() => { load(); }, [load]);

  return (
    <Box sx={{ minWidth: 0 }}>
      <Stack sx={{ flexDirection: { xs: "column", md: "row" }, justifyContent: "space-between", gap: 2, mb: 3 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>Órdenes de Trabajo</Typography>
          <Typography color="text.secondary">Control operativo, asignaciones, diagnóstico y avance del taller.</Typography>
        </Box>
        <Button variant="outlined" startIcon={<RefreshIcon />} onClick={load}>Actualizar</Button>
      </Stack>

      <Card sx={{ mb: 2 }}>
        <CardContent>
          <Stack sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "minmax(240px,2fr) repeat(3,minmax(150px,1fr))" }, gap: 2 }}>
            <TextField label="Buscar OT, cliente o patente" value={filters.q} onChange={(e) => setFilters((v) => ({ ...v, q: e.target.value }))} />
            <FormControl><InputLabel>Estado</InputLabel><Select label="Estado" value={filters.status} onChange={(e) => setFilters((v) => ({ ...v, status: e.target.value }))}><MenuItem value="">Todos</MenuItem>{ESTADOS.map((x) => <MenuItem key={x} value={x}>{x}</MenuItem>)}</Select></FormControl>
            <FormControl><InputLabel>Prioridad</InputLabel><Select label="Prioridad" value={filters.priority} onChange={(e) => setFilters((v) => ({ ...v, priority: e.target.value }))}><MenuItem value="">Todas</MenuItem>{PRIORIDADES.map((x) => <MenuItem key={x} value={x}>{x}</MenuItem>)}</Select></FormControl>
            <FormControl><InputLabel>Mecánico</InputLabel><Select label="Mecánico" value={filters.mechanic_id} onChange={(e) => setFilters((v) => ({ ...v, mechanic_id: e.target.value }))}><MenuItem value="">Todos</MenuItem>{mecanicos.map((x) => <MenuItem key={x.id} value={x.id}>{x.nombre}</MenuItem>)}</Select></FormControl>
          </Stack>
        </CardContent>
      </Card>

      <Card>
        <TableContainer sx={{ overflowX: "auto" }}>
          <Table sx={{ minWidth: 1050 }}>
            <TableHead><TableRow><TableCell>OT</TableCell><TableCell>Cliente</TableCell><TableCell>Vehículo</TableCell><TableCell>Estado</TableCell><TableCell>Prioridad</TableCell><TableCell>Mecánico</TableCell><TableCell>Ingreso</TableCell><TableCell align="right">Total</TableCell><TableCell align="right">Acción</TableCell></TableRow></TableHead>
            <TableBody>
              {loading && <TableRow><TableCell colSpan={9}><Stack sx={{ minHeight: 150, alignItems: "center", justifyContent: "center", gap: 1 }}><CircularProgress size={28}/><Typography color="text.secondary">Cargando órdenes...</Typography></Stack></TableCell></TableRow>}
              {!loading && ordenes.length === 0 && <TableRow><TableCell colSpan={9}><Alert severity="info">No existen órdenes para los filtros seleccionados.</Alert></TableCell></TableRow>}
              {!loading && ordenes.map((ot) => (
                <TableRow key={ot.id} hover>
                  <TableCell><strong>{ot.numero_ot}</strong></TableCell>
                  <TableCell>{ot.cliente?.nombre || "—"}</TableCell>
                  <TableCell>{ot.vehiculo ? `${ot.vehiculo.patente} · ${ot.vehiculo.marca} ${ot.vehiculo.modelo}` : "—"}</TableCell>
                  <TableCell><Chip size="small" color={colorEstado(ot.estado)} label={ot.estado}/></TableCell>
                  <TableCell>{ot.prioridad}</TableCell>
                  <TableCell>{ot.mecanico?.nombre || "Sin asignar"}</TableCell>
                  <TableCell>{new Date(ot.fecha_ingreso).toLocaleString("es-CL")}</TableCell>
                  <TableCell align="right">${Number(ot.total || 0).toLocaleString("es-CL")}</TableCell>
                  <TableCell align="right"><Button size="small" startIcon={<VisibilityIcon/>} onClick={() => navigate(`/ot/${ot.id}`)}>Abrir</Button></TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        </TableContainer>
      </Card>

      <Snackbar open={notice.open} autoHideDuration={5000} onClose={() => setNotice((v) => ({ ...v, open: false }))}><Alert severity={notice.severity} variant="filled">{String(notice.message)}</Alert></Snackbar>
    </Box>
  );
}
