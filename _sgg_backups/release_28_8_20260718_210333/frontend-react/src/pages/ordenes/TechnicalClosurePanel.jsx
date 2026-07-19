import { useEffect, useRef, useState } from "react";
import { Alert, Box, Button, Card, CardContent, Checkbox, CircularProgress, FormControlLabel, MenuItem, Stack, TextField, Typography } from "@mui/material";
import CameraAltIcon from "@mui/icons-material/CameraAlt";
import PictureAsPdfIcon from "@mui/icons-material/PictureAsPdf";
import LockIcon from "@mui/icons-material/Lock";
import { aprobarCierreTecnico, descargarCierreTecnicoPdf, devolverCierreTecnico, enviarCierreTecnico, guardarCierreTecnico, obtenerCierreTecnico, reabrirCierreTecnico } from "../../api/workOrdersApi";
import { subirFotoRecepcion } from "../../api/receptionPhotosApi";

const CHECKS = [
  ["area_limpia", "Área limpia y ordenada"], ["protecciones", "Protecciones reinstaladas"],
  ["prueba_funcional", "Prueba funcional realizada"], ["sin_fugas", "Sin fugas ni anomalías visibles"],
  ["herramientas_retiradas", "Herramientas y residuos retirados"],
];
const EMPTY = { checklist: {}, resultado: "", trabajo_realizado: "", recomendaciones: "", pendientes: "", recibido_por: "", estado: "BORRADOR", fotos_finales: 0 };
const text = (value) => String(value ?? "");
const normalizeClosure = (value = {}) => ({
  ...EMPTY,
  ...value,
  checklist: value?.checklist && typeof value.checklist === "object" ? value.checklist : {},
  resultado: text(value?.resultado),
  trabajo_realizado: text(value?.trabajo_realizado),
  recomendaciones: text(value?.recomendaciones),
  pendientes: text(value?.pendientes),
  recibido_por: text(value?.recibido_por),
  estado: text(value?.estado) || "BORRADOR",
  fotos_finales: Number(value?.fotos_finales || 0),
});

export default function TechnicalClosurePanel({ workOrderId, receptionId, role, onChanged }) {
  const [data, setData] = useState(EMPTY); const [busy, setBusy] = useState(false); const [notice, setNotice] = useState(null); const fileRef = useRef(null);
  const technician = role === "TECNICO", supervisor = role === "SUPERVISOR" || role === "ADMIN", admin = role === "ADMIN";
  const locked = data.estado === "APROBADO", editable = !locked && data.estado !== "PENDIENTE_REVISION" && (technician || supervisor);
  async function load() { try { setData(normalizeClosure(await obtenerCierreTecnico(workOrderId))); } catch (e) { setNotice({ severity: "error", text: "No fue posible cargar el cierre técnico." }); } }
  useEffect(() => { load(); }, [workOrderId]);
  async function run(fn, message) { setBusy(true); try { setData(normalizeClosure(await fn())); setNotice({ severity: "success", text: message }); onChanged?.(); } catch (e) { setNotice({ severity: "error", text: e?.response?.data?.error?.message || e?.response?.data?.detail || "No fue posible completar la operación." }); } finally { setBusy(false); } }
  const payload = () => ({ checklist: data.checklist, resultado: data.resultado, trabajo_realizado: data.trabajo_realizado, recomendaciones: data.recomendaciones || null, pendientes: data.pendientes || null, recibido_por: data.recibido_por || null });
  async function photo(e) { const file = e.target.files?.[0]; e.target.value = ""; if (!file) return; await run(async () => { await subirFotoRecepcion(receptionId, file, "Estado final del equipo", "FINAL"); await guardarCierreTecnico(workOrderId, payload()); return obtenerCierreTecnico(workOrderId); }, "Fotografía final registrada."); }
  async function pdf() { const blob = await descargarCierreTecnicoPdf(workOrderId); const url = URL.createObjectURL(blob); const a = document.createElement("a"); a.href = url; a.download = `OT_${workOrderId}_informe_tecnico.pdf`; a.click(); URL.revokeObjectURL(url); }
  return <Card sx={{ mb: 2, border: "1px solid", borderColor: locked ? "success.main" : "divider" }}><CardContent>
    <Stack direction={{ xs: "column", sm: "row" }} justifyContent="space-between" gap={1}><Box><Typography variant="h5" fontWeight={900}>Cierre técnico definitivo</Typography><Typography color="text.secondary">Una sola pantalla para terminar, documentar y enviar la OT.</Typography></Box><Alert severity={locked ? "success" : data.estado === "PENDIENTE_REVISION" ? "warning" : "info"}>{locked ? "Aprobado y bloqueado" : data.estado.replaceAll("_", " ")}</Alert></Stack>
    {notice && <Alert severity={notice.severity} onClose={() => setNotice(null)} sx={{ mt: 2 }}>{notice.text}</Alert>}
    <Typography variant="h6" sx={{ mt: 2 }}>Checklist final</Typography>
    <Stack>{CHECKS.map(([key,label]) => <FormControlLabel key={key} control={<Checkbox checked={Boolean(data.checklist?.[key])} disabled={!editable} onChange={e => setData(d => ({...d, checklist:{...d.checklist,[key]:e.target.checked}}))}/>} label={label}/>)}</Stack>
    <Stack display="grid" gridTemplateColumns={{ xs:"1fr", md:"1fr 1fr" }} gap={2} sx={{ mt: 1 }}>
      <TextField select label="Resultado final" value={data.resultado} disabled={!editable} onChange={e=>setData({...data,resultado:e.target.value})}><MenuItem value="OPERATIVO">Operativo</MenuItem><MenuItem value="OPERATIVO_CON_OBSERVACIONES">Operativo con observaciones</MenuItem><MenuItem value="FUERA_DE_SERVICIO">Fuera de servicio</MenuItem></TextField>
      <TextField label="Recibido por" value={data.recibido_por} disabled={!editable} onChange={e=>setData({...data,recibido_por:e.target.value})}/>
      <TextField label="Trabajo realizado" multiline minRows={4} value={data.trabajo_realizado} disabled={!editable} onChange={e=>setData({...data,trabajo_realizado:e.target.value})}/>
      <TextField label="Recomendaciones" multiline minRows={4} value={data.recomendaciones} disabled={!editable} onChange={e=>setData({...data,recomendaciones:e.target.value})}/>
      <TextField label="Pendientes / restricciones" multiline minRows={3} value={data.pendientes} disabled={!editable} onChange={e=>setData({...data,pendientes:e.target.value})}/>
      <Box><Typography fontWeight={700}>Fotos finales: {data.fotos_finales}</Typography><Button fullWidth variant="outlined" startIcon={<CameraAltIcon/>} disabled={!editable || !receptionId || busy} onClick={()=>fileRef.current?.click()}>Tomar foto final</Button><input ref={fileRef} hidden type="file" accept="image/*" capture="environment" onChange={photo}/></Box>
    </Stack>
    <Stack direction={{ xs:"column", sm:"row" }} gap={1} sx={{ mt: 2 }}>
      {editable && <Button fullWidth variant="outlined" disabled={busy || !data.resultado || text(data.trabajo_realizado).trim().length < 3} onClick={()=>run(()=>guardarCierreTecnico(workOrderId,payload()),"Borrador guardado.")}>Guardar borrador</Button>}
      {technician && editable && <Button fullWidth variant="contained" disabled={busy} onClick={()=>run(()=>enviarCierreTecnico(workOrderId),"Enviado al Supervisor.")}>Completar y enviar</Button>}
      {supervisor && data.estado === "PENDIENTE_REVISION" && <><Button fullWidth color="warning" variant="outlined" onClick={()=>{const c=prompt("Indica qué debe corregir el Técnico:"); if(c) run(()=>devolverCierreTecnico(workOrderId,c),"Devuelto al Técnico.");}}>Devolver</Button><Button fullWidth color="success" variant="contained" onClick={()=>run(()=>aprobarCierreTecnico(workOrderId),"OT aprobada y bloqueada.")}>Aprobar cierre</Button></>}
      {locked && <Button fullWidth startIcon={<PictureAsPdfIcon/>} variant="contained" onClick={pdf}>Descargar PDF técnico</Button>}
      {admin && locked && <Button fullWidth color="warning" startIcon={<LockIcon/>} variant="outlined" onClick={()=>{const m=prompt("Motivo obligatorio de reapertura:"); if(m) run(()=>reabrirCierreTecnico(workOrderId,m),"OT reabierta con auditoría.");}}>Reabrir OT</Button>}
    </Stack>{busy && <CircularProgress size={20} sx={{ mt:1 }}/>}</CardContent></Card>;
}
