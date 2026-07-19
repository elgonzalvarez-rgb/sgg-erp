import { useCallback, useEffect, useMemo, useState } from "react";
import { Alert, Box, Button, Card, CardContent, Chip, Divider, Stack, TextField, Typography } from "@mui/material";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import PauseIcon from "@mui/icons-material/Pause";
import StopIcon from "@mui/icons-material/Stop";
import NotesIcon from "@mui/icons-material/Notes";
import { agregarBitacoraTecnica, finalizarEjecucionOrden, iniciarEjecucionOrden, obtenerEjecucionOrden, pausarEjecucionOrden, reanudarEjecucionOrden } from "../../api/workOrdersApi";
import { useAuth } from "../../context/AuthContext";

function formatSeconds(value) {
  const total = Math.max(Number(value || 0), 0);
  const hours = Math.floor(total / 3600);
  const minutes = Math.floor((total % 3600) / 60);
  const seconds = total % 60;
  return [hours, minutes, seconds].map((item) => String(item).padStart(2, "0")).join(":");
}

function errorMessage(error) {
  return error?.response?.data?.error?.message || error?.response?.data?.detail || "No fue posible completar la operación.";
}

export default function WorkExecutionPanel({ workOrderId, mechanicAssigned, editable, onChanged }) {
  const { usuario } = useAuth();
  const isTechnician = usuario?.role?.code === "TECNICO";
  const [summary, setSummary] = useState(null);
  const [comment, setComment] = useState("");
  const [log, setLog] = useState("");
  const [busy, setBusy] = useState(false);
  const [notice, setNotice] = useState(null);
  const [clock, setClock] = useState(() => Date.now());

  const load = useCallback(async () => {
    try { setSummary(await obtenerEjecucionOrden(workOrderId)); }
    catch (error) { setNotice({ severity: "error", message: errorMessage(error) }); }
  }, [workOrderId]);

  useEffect(() => { load(); }, [load]);
  useEffect(() => {
    const timer = window.setInterval(() => setClock(Date.now()), 1000);
    return () => window.clearInterval(timer);
  }, []);

  const elapsed = useMemo(() => {
    const active = summary?.active;
    if (!active) return summary?.total_seconds || 0;
    if (active.estado !== "EN_CURSO") return active.segundos_totales;
    const base = Number(active.segundos_acumulados || 0);
    const started = new Date(active.iniciado_en).getTime();
    return base + Math.max(Math.floor((clock - started) / 1000), 0);
  }, [summary, clock]);

  async function execute(fn, message) {
    setBusy(true);
    try {
      setSummary(await fn());
      setComment("");
      setNotice({ severity: "success", message });
      await onChanged?.();
    } catch (error) { setNotice({ severity: "error", message: errorMessage(error) }); }
    finally { setBusy(false); }
  }

  async function saveLog() {
    if (log.trim().length < 3) return;
    setBusy(true);
    try {
      await agregarBitacoraTecnica(workOrderId, log.trim());
      setLog("");
      setNotice({ severity: "success", message: "Bitácora técnica registrada." });
      await onChanged?.();
    } catch (error) { setNotice({ severity: "error", message: errorMessage(error) }); }
    finally { setBusy(false); }
  }

  const state = summary?.active?.estado || "SIN EJECUCIÓN";

  return <Card sx={{ mb: 2 }}>
    <CardContent>
      <Stack direction={{ xs: "column", md: "row" }} gap={2} sx={{ justifyContent: "space-between", }}>
        <Box>
          <Typography variant="h6">Ejecución del trabajo</Typography>
          <Typography variant="h3" sx={{ fontWeight: 700, mt: 1 }}>{formatSeconds(elapsed)}</Typography>
          <Stack direction="row" gap={1} mt={1}><Chip label={state} color={state === "EN_CURSO" ? "success" : state === "PAUSADA" ? "warning" : "default"} /><Typography color="text.secondary">Tiempo efectivo acumulado</Typography></Stack>
        </Box>
        <Stack gap={1} sx={{ minWidth: { md: 310 } }}>
          <TextField size="small" label="Comentario de ejecución" value={comment} onChange={(event) => setComment(event.target.value)} />
          <Stack direction="row" gap={1} sx={{ flexWrap: "wrap", }}>
            {!summary?.active && <Button variant="contained" startIcon={<PlayArrowIcon />} disabled={busy || !editable || !mechanicAssigned} onClick={() => execute(() => iniciarEjecucionOrden(workOrderId, comment.trim() || null), "Trabajo iniciado.")}>Iniciar</Button>}
            {state === "EN_CURSO" && <Button variant="outlined" startIcon={<PauseIcon />} disabled={busy} onClick={() => execute(() => pausarEjecucionOrden(workOrderId, comment.trim() || null), "Trabajo pausado.")}>Pausar</Button>}
            {state === "PAUSADA" && <Button variant="contained" startIcon={<PlayArrowIcon />} disabled={busy} onClick={() => execute(() => reanudarEjecucionOrden(workOrderId, comment.trim() || null), "Trabajo reanudado.")}>Reanudar</Button>}
            {summary?.active && <Button color={isTechnician ? "primary" : "error"} variant={isTechnician ? "contained" : "outlined"} startIcon={<StopIcon />} disabled={busy} onClick={() => execute(() => finalizarEjecucionOrden(workOrderId, comment.trim() || null), isTechnician ? "Trabajo enviado al Supervisor." : "Trabajo finalizado.")}>{isTechnician ? "Finalizar y enviar al Supervisor" : "Finalizar"}</Button>}
          </Stack>
          {!mechanicAssigned && <Alert severity="warning">Asigna un mecánico antes de iniciar.</Alert>}
        </Stack>
      </Stack>
      <Divider sx={{ my: 2 }} />
      <Stack direction={{ xs: "column", md: "row" }} gap={1}>
        <TextField fullWidth multiline minRows={2} label="Nueva entrada de bitácora técnica" value={log} onChange={(event) => setLog(event.target.value)} />
        <Button variant="outlined" startIcon={<NotesIcon />} disabled={busy || !editable || log.trim().length < 3} onClick={saveLog}>Registrar</Button>
      </Stack>
      {notice && <Alert severity={notice.severity} sx={{ mt: 2 }} onClose={() => setNotice(null)}>{notice.message}</Alert>}
    </CardContent>
  </Card>;
}
