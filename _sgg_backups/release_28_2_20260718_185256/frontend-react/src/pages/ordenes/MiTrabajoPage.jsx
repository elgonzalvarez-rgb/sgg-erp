import { useCallback, useEffect, useMemo, useState } from "react";
import { Alert, Box, Button, Card, CardContent, Chip, CircularProgress, Stack, Typography } from "@mui/material";
import AssignmentTurnedInIcon from "@mui/icons-material/AssignmentTurnedIn";
import RefreshIcon from "@mui/icons-material/Refresh";
import PlayCircleIcon from "@mui/icons-material/PlayCircle";
import { useNavigate } from "react-router-dom";
import { listarOrdenesTrabajo, tomarOrdenTrabajo } from "../../api/workOrdersApi";
import { useAuth } from "../../context/AuthContext";

function errorMessage(error) {
  return error?.response?.data?.error?.message || error?.response?.data?.detail || "No fue posible completar la operación.";
}

export default function MiTrabajoPage() {
  const navigate = useNavigate();
  const { usuario } = useAuth();
  const [orders, setOrders] = useState([]);
  const [loading, setLoading] = useState(true);
  const [busyId, setBusyId] = useState(null);
  const [notice, setNotice] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listarOrdenesTrabajo({ limit: 100 });
      setOrders(Array.isArray(data) ? data : []);
    } catch (error) {
      setNotice({ severity: "error", message: errorMessage(error) });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const mine = useMemo(() => orders.filter((item) => item.mecanico?.id === usuario?.id), [orders, usuario?.id]);
  const available = useMemo(() => orders.filter((item) => !item.mecanico), [orders]);

  async function claim(id) {
    setBusyId(id);
    try {
      const order = await tomarOrdenTrabajo(id);
      navigate(`/ot/${order.id}`);
    } catch (error) {
      setNotice({ severity: "error", message: errorMessage(error) });
      await load();
    } finally {
      setBusyId(null);
    }
  }

  function WorkCard({ order, owned }) {
    return (
      <Card variant="outlined">
        <CardContent>
          <Stack direction="row" gap={1} sx={{ justifyContent: "space-between", alignItems: "flex-start" }}>
            <Box>
              <Typography variant="h6" fontWeight={850}>{order.numero_ot}</Typography>
              <Typography fontWeight={700}>{order.cliente?.nombre}</Typography>
              <Typography color="text.secondary">{order.vehiculo?.patente} · {order.vehiculo?.marca} {order.vehiculo?.modelo}</Typography>
            </Box>
            <Chip size="small" color={owned ? "primary" : "success"} label={owned ? order.estado : "Disponible"} />
          </Stack>
          <Typography sx={{ my: 2 }}>{order.descripcion || "Sin descripción de ingreso."}</Typography>
          <Button fullWidth variant="contained" startIcon={owned ? <PlayCircleIcon /> : <AssignmentTurnedInIcon />} disabled={busyId === order.id} onClick={() => owned ? navigate(`/ot/${order.id}`) : claim(order.id)}>
            {owned ? "Gestionar trabajo" : "Tomar recepción"}
          </Button>
        </CardContent>
      </Card>
    );
  }

  return (
    <Stack spacing={3}>
      <Stack direction={{ xs: "column", sm: "row" }} gap={2} sx={{ justifyContent: "space-between", alignItems: { sm: "center" } }}>
        <Box><Typography variant="overline">Técnico en terreno</Typography><Typography variant="h4" fontWeight={900}>Mi trabajo</Typography><Typography color="text.secondary">Toma una recepción, registra inspección y fotografías, ejecuta el trabajo y envíalo al Supervisor.</Typography></Box>
        <Button startIcon={<RefreshIcon />} onClick={load}>Actualizar</Button>
      </Stack>
      {notice && <Alert severity={notice.severity} onClose={() => setNotice(null)}>{notice.message}</Alert>}
      {loading ? <Stack sx={{ minHeight: 220, alignItems: "center", justifyContent: "center" }}><CircularProgress /></Stack> : (
        <>
          <Box><Typography variant="h6" fontWeight={850} mb={1.5}>Mis trabajos ({mine.length})</Typography><Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "repeat(2,1fr)" }, gap: 2 }}>{mine.length ? mine.map((item) => <WorkCard key={item.id} order={item} owned />) : <Alert severity="info">No tienes trabajos tomados.</Alert>}</Box></Box>
          <Box><Typography variant="h6" fontWeight={850} mb={1.5}>Recepciones disponibles ({available.length})</Typography><Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "repeat(2,1fr)" }, gap: 2 }}>{available.length ? available.map((item) => <WorkCard key={item.id} order={item} />) : <Alert severity="success">No existen recepciones pendientes de asignación.</Alert>}</Box></Box>
        </>
      )}
    </Stack>
  );
}
