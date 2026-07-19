import { useEffect, useState } from "react";
import { Alert, Box, Button, Card, CardContent, Grid, Stack, TextField, Typography } from "@mui/material";
import DownloadIcon from "@mui/icons-material/Download";
import { descargarReporteEjecutivo, obtenerReporteEjecutivo } from "../../api/commercialExperienceApi";

const money = (value) => Number(value || 0).toLocaleString("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 });
function save(blob, name) { const url = URL.createObjectURL(blob); const anchor = document.createElement("a"); anchor.href = url; anchor.download = name; anchor.click(); URL.revokeObjectURL(url); }
export default function ReportesEjecutivosPage() {
  const [filters, setFilters] = useState({ start: "", end: "" }); const [data, setData] = useState(null); const [error, setError] = useState("");
  const params = Object.fromEntries(Object.entries(filters).filter(([, value]) => value));
  async function load() { try { setData(await obtenerReporteEjecutivo(params)); setError(""); } catch { setError("No fue posible generar el reporte ejecutivo."); } }
  useEffect(() => { load(); }, []);
  const cards = data ? [
    ["OT terminadas", `${data.operacion.ot_terminadas} / ${data.operacion.ot_total}`], ["Cumplimiento", `${data.operacion.cumplimiento_porcentaje}%`],
    ["Conversión comercial", `${data.comercial.conversion_porcentaje}%`], ["Ticket promedio", money(data.comercial.ticket_promedio)],
    ["Ingresos", money(data.finanzas.ingresos)], ["Margen", money(data.finanzas.margen)], ["Margen %", `${data.finanzas.margen_porcentaje}%`],
    ["Preventivos vencidos", data.preventivo.vencidos],
  ] : [];
  return <Stack spacing={3}><Box><Typography variant="h4" sx={{ fontWeight: 700 }}>Reportes ejecutivos y KPIs</Typography><Typography color="text.secondary">Operación, conversión, rentabilidad y mantenimiento en una sola vista.</Typography></Box>
    <Card><CardContent><Stack direction={{ xs: "column", md: "row" }} gap={2}><TextField type="date" label="Desde" InputLabelProps={{ shrink: true }} value={filters.start} onChange={(e) => setFilters((v) => ({ ...v, start: e.target.value }))}/><TextField type="date" label="Hasta" InputLabelProps={{ shrink: true }} value={filters.end} onChange={(e) => setFilters((v) => ({ ...v, end: e.target.value }))}/><Button variant="contained" onClick={load}>Aplicar</Button><Button startIcon={<DownloadIcon/>} onClick={async () => save(await descargarReporteEjecutivo("pdf", params), "SGG_reporte_ejecutivo.pdf")}>PDF</Button><Button startIcon={<DownloadIcon/>} onClick={async () => save(await descargarReporteEjecutivo("csv", params), "SGG_reporte_ejecutivo.csv")}>Excel/CSV</Button></Stack></CardContent></Card>
    {error && <Alert severity="error">{error}</Alert>}<Grid container spacing={2}>{cards.map(([label, value]) => <Grid item xs={12} sm={6} lg={3} key={label}><Card><CardContent><Typography color="text.secondary">{label}</Typography><Typography variant="h4" sx={{ fontWeight: 700 }}>{value}</Typography></CardContent></Card></Grid>)}</Grid>
  </Stack>;
}
