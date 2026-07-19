import { useEffect, useState } from "react";
import { Alert, Box, Button, Card, CardContent, Chip, Dialog, DialogActions, DialogContent, DialogTitle, Grid, Stack, TextField, Typography } from "@mui/material";
import { actualizarCostosRentabilidad, obtenerRentabilidad } from "../../api/commercialExperienceApi";

const money = (value) => Number(value || 0).toLocaleString("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 });
export default function RentabilidadPage() {
  const [data, setData] = useState(null); const [error, setError] = useState(""); const [editing, setEditing] = useState(null);
  async function load() { try { setData(await obtenerRentabilidad()); setError(""); } catch { setError("No fue posible cargar la rentabilidad."); } }
  useEffect(() => { load(); }, []);
  return <Stack spacing={3}>
    <Box><Typography variant="h4" sx={{ fontWeight: 700 }}>Finanzas y rentabilidad</Typography><Typography color="text.secondary">Ingresos autorizados, costos reales y margen por orden de trabajo.</Typography></Box>
    {error && <Alert severity="error">{error}</Alert>}
    {data && <><Grid container spacing={2}>{[
      ["Ingresos", money(data.ingreso_total)], ["Costos reales", money(data.costo_total)], ["Margen", money(data.margen_total)], ["Margen porcentual", `${data.margen_porcentaje}%`],
    ].map(([label, value]) => <Grid item xs={12} sm={6} lg={3} key={label}><Card><CardContent><Typography color="text.secondary">{label}</Typography><Typography variant="h4" sx={{ fontWeight: 700 }}>{value}</Typography></CardContent></Card></Grid>)}</Grid>
    <Stack gap={1}>{data.ordenes.map((row) => <Card key={row.work_order_id}><CardContent><Stack direction={{ xs: "column", md: "row" }} gap={2} sx={{ alignItems: { md: "center" }, justifyContent: "space-between" }}>
      <Box><Typography sx={{ fontWeight: 700 }}>{row.numero_ot} · {row.cliente}</Typography><Typography variant="body2" color="text.secondary">Ingreso {money(row.ingreso)} · Costos {money(row.costo_total)}</Typography></Box>
      <Stack direction="row" gap={1} sx={{ alignItems: "center" }}><Chip label={`${row.margen_porcentaje}%`} color={row.margen >= 0 ? "success" : "error"}/><Typography sx={{ fontWeight: 700 }}>{money(row.margen)}</Typography><Button onClick={() => setEditing({ ...row })}>Costos reales</Button></Stack>
    </Stack></CardContent></Card>)}</Stack></>}
    <Dialog open={Boolean(editing)} onClose={() => setEditing(null)} fullWidth maxWidth="sm"><DialogTitle>Costos reales · {editing?.numero_ot}</DialogTitle><DialogContent><Stack gap={2} sx={{ mt: 1 }}><TextField type="number" label="Costo real de mano de obra" value={editing?.costo_mano_obra ?? 0} onChange={(e) => setEditing((v) => ({ ...v, costo_mano_obra: e.target.value }))}/><TextField type="number" label="Otros costos reales" value={editing?.otros_costos ?? 0} onChange={(e) => setEditing((v) => ({ ...v, otros_costos: e.target.value }))}/></Stack></DialogContent><DialogActions><Button onClick={() => setEditing(null)}>Cancelar</Button><Button variant="contained" onClick={async () => { await actualizarCostosRentabilidad(editing.work_order_id, { costo_mano_obra_real: Number(editing.costo_mano_obra || 0), otros_costos_reales: Number(editing.otros_costos || 0) }); setEditing(null); await load(); }}>Guardar</Button></DialogActions></Dialog>
  </Stack>;
}
