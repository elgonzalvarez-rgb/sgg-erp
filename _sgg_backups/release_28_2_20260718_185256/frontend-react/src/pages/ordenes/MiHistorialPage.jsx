import { useCallback, useEffect, useMemo, useState } from "react";
import { Alert, Box, Button, Card, CardActionArea, CardContent, Chip, CircularProgress, MenuItem, Stack, TextField, Typography } from "@mui/material";
import HistoryIcon from "@mui/icons-material/History";
import RefreshIcon from "@mui/icons-material/Refresh";
import { useNavigate } from "react-router-dom";
import { listarOrdenesTrabajo } from "../../api/workOrdersApi";

const CLOSED = new Set(["Terminada", "Entregada", "Cancelada"]);
export default function MiHistorialPage() {
  const navigate=useNavigate(); const [orders,setOrders]=useState([]); const [loading,setLoading]=useState(true); const [query,setQuery]=useState(""); const [status,setStatus]=useState(""); const [error,setError]=useState("");
  const load=useCallback(async()=>{setLoading(true);setError("");try{const data=await listarOrdenesTrabajo({limit:200});setOrders(Array.isArray(data)?data:[]);}catch(e){setError(e?.response?.data?.error?.message||"No fue posible cargar tu historial.");}finally{setLoading(false);}},[]);
  useEffect(()=>{load();},[load]);
  const history=useMemo(()=>orders.filter(o=>CLOSED.has(o.estado)||o.cierre_estado==="APROBADO").filter(o=>!status||o.estado===status).filter(o=>{const q=query.trim().toLowerCase();return !q||[o.numero_ot,o.cliente?.nombre,o.vehiculo?.patente,o.vehiculo?.marca,o.vehiculo?.modelo].filter(Boolean).join(" ").toLowerCase().includes(q);}),[orders,query,status]);
  return <Stack spacing={2.5}><Stack direction={{xs:"column",sm:"row"}} justifyContent="space-between" gap={2}><Box><Typography variant="overline">Trazabilidad personal</Typography><Typography variant="h4" fontWeight={900}>Mi historial de OT</Typography><Typography color="text.secondary">Consulta únicamente los trabajos que te fueron asignados. Las OT cerradas son de solo lectura.</Typography></Box><Button startIcon={<RefreshIcon/>} onClick={load}>Actualizar</Button></Stack>
    <Stack direction={{xs:"column",sm:"row"}} gap={2}><TextField fullWidth label="Buscar OT, cliente o equipo" value={query} onChange={e=>setQuery(e.target.value)}/><TextField select label="Estado" value={status} onChange={e=>setStatus(e.target.value)} sx={{minWidth:200}}><MenuItem value="">Todos</MenuItem><MenuItem value="Terminada">Terminadas</MenuItem><MenuItem value="Entregada">Entregadas</MenuItem><MenuItem value="Cancelada">Canceladas</MenuItem></TextField></Stack>
    {error&&<Alert severity="error">{error}</Alert>}{loading?<Stack alignItems="center" py={8}><CircularProgress/></Stack>:<Box sx={{display:"grid",gridTemplateColumns:{xs:"1fr",md:"repeat(2,1fr)"},gap:2}}>{history.length?history.map(o=><Card key={o.id} variant="outlined"><CardActionArea onClick={()=>navigate(`/ot/${o.id}`)}><CardContent><Stack direction="row" justifyContent="space-between"><Typography variant="h6" fontWeight={850}>{o.numero_ot}</Typography><Chip size="small" label={o.estado}/></Stack><Typography fontWeight={700}>{o.cliente?.nombre}</Typography><Typography color="text.secondary">{o.vehiculo?.patente} · {o.vehiculo?.marca} {o.vehiculo?.modelo}</Typography><Button startIcon={<HistoryIcon/>} sx={{mt:1,px:0}}>Consultar OT</Button></CardContent></CardActionArea></Card>):<Alert severity="info">Todavía no tienes OT cerradas en tu historial.</Alert>}</Box>}
  </Stack>;
}
