import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert, Box, Button, Card, CardContent, Chip, CircularProgress, Dialog, DialogActions,
  DialogContent, DialogTitle, Divider, FormControl, InputLabel, MenuItem, Select,
  Snackbar, Stack, TextField, Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import EngineeringIcon from "@mui/icons-material/Engineering";
import SyncAltIcon from "@mui/icons-material/SyncAlt";
import SaveIcon from "@mui/icons-material/Save";
import { useNavigate, useParams } from "react-router-dom";
import { actualizarDiagnostico, asignarMecanico, cambiarEstadoOrden, listarMecanicos, obtenerOrdenTrabajo } from "../../api/workOrdersApi";

const TRANSITIONS = {
  "Recepción": ["Diagnóstico", "Cancelada"],
  "Diagnóstico": ["Cotización", "En reparación", "Pausada", "Cancelada"],
  "Cotización": ["Esperando aprobación", "En reparación", "Cancelada"],
  "Esperando aprobación": ["En reparación", "Cancelada"],
  "En reparación": ["Esperando repuestos", "Pausada", "Control de calidad", "Cancelada"],
  "Esperando repuestos": ["En reparación", "Cancelada"],
  "Pausada": ["Diagnóstico", "En reparación", "Cancelada"],
  "Control de calidad": ["En reparación", "Terminada"],
  "Terminada": ["Entregada", "En reparación"],
  "Entregada": [], "Cancelada": [],
};

function msg(error, fallback) { return error?.response?.data?.error?.message || error?.response?.data?.detail || fallback; }

export default function OrdenDetallePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [ot, setOt] = useState(null);
  const [mecanicos, setMecanicos] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [mechanicOpen, setMechanicOpen] = useState(false);
  const [statusOpen, setStatusOpen] = useState(false);
  const [mechanicId, setMechanicId] = useState("");
  const [nextStatus, setNextStatus] = useState("");
  const [comment, setComment] = useState("");
  const [diagnosis, setDiagnosis] = useState("");
  const [observations, setObservations] = useState("");
  const [notice, setNotice] = useState({ open: false, severity: "success", message: "" });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [data, mechanics] = await Promise.all([obtenerOrdenTrabajo(id), listarMecanicos()]);
      setOt(data); setMecanicos(mechanics); setMechanicId(data.mecanico?.id || "");
      setDiagnosis(data.diagnostico || ""); setObservations(data.observaciones || "");
    } catch (error) { setNotice({ open: true, severity: "error", message: msg(error, "No fue posible cargar la OT.") }); }
    finally { setLoading(false); }
  }, [id]);
  useEffect(() => { load(); }, [load]);
  const transitions = useMemo(() => TRANSITIONS[ot?.estado] || [], [ot?.estado]);

  async function action(fn, success) {
    setSaving(true);
    try { const updated = await fn(); setOt(updated); setNotice({ open: true, severity: "success", message: success }); return true; }
    catch (error) { setNotice({ open: true, severity: "error", message: msg(error, "No fue posible completar la operación.") }); return false; }
    finally { setSaving(false); }
  }

  if (loading) return <Stack sx={{ minHeight: "55vh", alignItems: "center", justifyContent: "center" }}><CircularProgress/></Stack>;
  if (!ot) return <Alert severity="error">Orden de trabajo no encontrada.</Alert>;

  return (
    <Box sx={{ minWidth: 0 }}>
      <Button startIcon={<ArrowBackIcon/>} onClick={() => navigate("/ot")} sx={{ mb: 2 }}>Volver a órdenes</Button>
      <Stack sx={{ flexDirection: { xs: "column", md: "row" }, justifyContent: "space-between", gap: 2, mb: 3 }}>
        <Box><Typography variant="h4" sx={{ fontWeight: 700 }}>{ot.numero_ot}</Typography><Typography color="text.secondary">{ot.cliente?.nombre} · {ot.vehiculo?.patente} · {ot.vehiculo?.marca} {ot.vehiculo?.modelo}</Typography></Box>
        <Stack sx={{ flexDirection: "row", flexWrap: "wrap", gap: 1 }}><Chip color="info" label={ot.estado}/><Chip variant="outlined" label={ot.prioridad}/><Button variant="outlined" startIcon={<EngineeringIcon/>} onClick={() => setMechanicOpen(true)}>Asignar mecánico</Button><Button variant="contained" startIcon={<SyncAltIcon/>} disabled={!transitions.length} onClick={() => setStatusOpen(true)}>Cambiar estado</Button></Stack>
      </Stack>

      <Stack sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", lg: "2fr 1fr" }, gap: 2 }}>
        <Stack sx={{ gap: 2 }}>
          <Card><CardContent><Typography variant="h6">Información operativa</Typography><Divider sx={{ my: 2 }}/><Stack sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(2,1fr)" }, gap: 2 }}><Box><Typography color="text.secondary">Descripción de falla</Typography><Typography>{ot.descripcion || "—"}</Typography></Box><Box><Typography color="text.secondary">Mecánico asignado</Typography><Typography>{ot.mecanico?.nombre || "Sin asignar"}</Typography></Box><Box><Typography color="text.secondary">Kilometraje</Typography><Typography>{Number(ot.kilometraje || 0).toLocaleString("es-CL")} km</Typography></Box><Box><Typography color="text.secondary">Ingreso</Typography><Typography>{new Date(ot.fecha_ingreso).toLocaleString("es-CL")}</Typography></Box></Stack></CardContent></Card>
          <Card><CardContent><Typography variant="h6">Diagnóstico técnico</Typography><Divider sx={{ my: 2 }}/><TextField fullWidth multiline minRows={5} label="Diagnóstico" value={diagnosis} onChange={(e) => setDiagnosis(e.target.value)} sx={{ mb: 2 }}/><TextField fullWidth multiline minRows={3} label="Observaciones" value={observations} onChange={(e) => setObservations(e.target.value)}/><Stack sx={{ alignItems: "flex-end", mt: 2 }}><Button variant="contained" startIcon={<SaveIcon/>} disabled={saving || diagnosis.trim().length < 3} onClick={() => action(() => actualizarDiagnostico(id, { diagnostico: diagnosis, observaciones: observations || null }), "Diagnóstico actualizado.")}>Guardar diagnóstico</Button></Stack></CardContent></Card>
        </Stack>
        <Card><CardContent><Typography variant="h6">Historial</Typography><Divider sx={{ my: 2 }}/><Stack sx={{ gap: 2 }}>{ot.historial?.length ? [...ot.historial].sort((a,b) => new Date(b.fecha)-new Date(a.fecha)).map((h) => <Box key={h.id} sx={{ borderLeft: "3px solid", borderColor: "primary.main", pl: 2 }}><Typography sx={{ fontWeight: 600 }}>{h.accion.replaceAll("_", " ")}</Typography><Typography variant="body2">{h.estado_anterior && h.estado_nuevo ? `${h.estado_anterior} → ${h.estado_nuevo}` : h.comentario || "Sin comentario"}</Typography><Typography variant="caption" color="text.secondary">{new Date(h.fecha).toLocaleString("es-CL")} · {h.usuario?.nombre || "Sistema"}</Typography></Box>) : <Alert severity="info">Aún no hay eventos registrados.</Alert>}</Stack></CardContent></Card>
      </Stack>

      <Dialog open={mechanicOpen} onClose={() => setMechanicOpen(false)} fullWidth maxWidth="sm"><DialogTitle>Asignar mecánico</DialogTitle><DialogContent><FormControl fullWidth sx={{ mt: 1 }}><InputLabel>Mecánico</InputLabel><Select label="Mecánico" value={mechanicId} onChange={(e) => setMechanicId(e.target.value)}><MenuItem value="">Sin asignar</MenuItem>{mecanicos.map((m) => <MenuItem key={m.id} value={m.id}>{m.nombre} · {m.correo}</MenuItem>)}</Select></FormControl><TextField fullWidth multiline minRows={2} label="Comentario" value={comment} onChange={(e) => setComment(e.target.value)} sx={{ mt: 2 }}/></DialogContent><DialogActions><Button onClick={() => setMechanicOpen(false)}>Cancelar</Button><Button variant="contained" disabled={saving} onClick={async () => { if (await action(() => asignarMecanico(id, { mecanico_id: mechanicId ? Number(mechanicId) : null, comentario: comment || null }), "Asignación actualizada.")) { setMechanicOpen(false); setComment(""); } }}>Guardar</Button></DialogActions></Dialog>

      <Dialog open={statusOpen} onClose={() => setStatusOpen(false)} fullWidth maxWidth="sm"><DialogTitle>Cambiar estado</DialogTitle><DialogContent><FormControl fullWidth sx={{ mt: 1 }}><InputLabel>Nuevo estado</InputLabel><Select label="Nuevo estado" value={nextStatus} onChange={(e) => setNextStatus(e.target.value)}>{transitions.map((s) => <MenuItem key={s} value={s}>{s}</MenuItem>)}</Select></FormControl><TextField fullWidth multiline minRows={3} label="Comentario del cambio" value={comment} onChange={(e) => setComment(e.target.value)} sx={{ mt: 2 }}/></DialogContent><DialogActions><Button onClick={() => setStatusOpen(false)}>Cancelar</Button><Button variant="contained" disabled={saving || !nextStatus} onClick={async () => { if (await action(() => cambiarEstadoOrden(id, { estado: nextStatus, comentario: comment || null }), "Estado actualizado.")) { setStatusOpen(false); setNextStatus(""); setComment(""); } }}>Cambiar estado</Button></DialogActions></Dialog>
      <Snackbar open={notice.open} autoHideDuration={5000} onClose={() => setNotice((v) => ({ ...v, open: false }))}><Alert variant="filled" severity={notice.severity}>{String(notice.message)}</Alert></Snackbar>
    </Box>
  );
}
