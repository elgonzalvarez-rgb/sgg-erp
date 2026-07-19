import { useEffect, useState } from "react";
import { Alert, Button, Card, CardContent, Chip, MenuItem, Stack, TextField, Typography } from "@mui/material";
import { actualizarSuscripcion, obtenerSuscripcion } from "../../api/commercialExperienceApi";

const PLANES = [
  ["STARTER", "Starter · 3 usuarios · $59.900"],
  ["PROFESIONAL", "Profesional · 10 usuarios · $79.900"],
  ["PREMIUM", "Premium · 25 usuarios · $119.900"],
  ["ENTERPRISE", "Enterprise · 50 usuarios · $179.900"],
];
export default function PlanComercialPage() {
  const [data, setData] = useState(null); const [message, setMessage] = useState("");
  const load = () => obtenerSuscripcion().then(setData).catch(() => setMessage("No fue posible consultar el plan."));
  useEffect(load, []);
  if (!data) return <Alert severity="info">{message || "Cargando plan comercial..."}</Alert>;
  const save = async () => { try { setData(await actualizarSuscripcion(data)); setMessage("Plan y contrato guardados."); } catch (e) { setMessage(e.response?.data?.detail || "No fue posible guardar."); } };
  return <Stack spacing={3}>
    <div><Typography variant="h4" fontWeight={800}>Plan y capacidad SGG</Typography><Typography color="text.secondary">Control contractual y límites reales de la instalación.</Typography></div>
    {message && <Alert severity="info">{message}</Alert>}
    <Card><CardContent><Stack spacing={2}>
      <Stack direction="row" spacing={1}><Chip color="success" label={data.status}/><Chip label={`${data.active_users} de ${data.max_users} usuarios activos`}/></Stack>
      <TextField select label="Plan" value={data.plan_code} onChange={(e) => setData({...data, plan_code:e.target.value})}>{PLANES.map(([v,l])=><MenuItem key={v} value={v}>{l}</MenuItem>)}</TextField>
      <TextField select label="Estado" value={data.status} onChange={(e)=>setData({...data,status:e.target.value})}>{["ACTIVO","PILOTO","SUSPENDIDO","VENCIDO"].map(v=><MenuItem key={v} value={v}>{v}</MenuItem>)}</TextField>
      <TextField label="Empresa" value={data.company_name || ""} onChange={(e)=>setData({...data,company_name:e.target.value})}/>
      <TextField label="Número de contrato" value={data.contract_number || ""} onChange={(e)=>setData({...data,contract_number:e.target.value})}/>
      <Typography fontWeight={700}>Valor mensual: ${Number(data.price_monthly_clp).toLocaleString("es-CL")} CLP</Typography>
      <Typography color="text.secondary">{data.features.join(" · ")}</Typography>
      <Button variant="contained" onClick={save}>Guardar configuración comercial</Button>
    </Stack></CardContent></Card>
  </Stack>;
}
