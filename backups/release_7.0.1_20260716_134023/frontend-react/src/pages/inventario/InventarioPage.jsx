import { useEffect, useMemo, useState } from "react";
import { Alert, Box, Button, Card, CardContent, Chip, Dialog, DialogActions, DialogContent, DialogTitle, Stack, TextField, Typography } from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import SwapVertIcon from "@mui/icons-material/SwapVert";
import { useNavigate } from "react-router-dom";
import InventarioTable from "../../components/inventario/InventarioTable";
import { obtenerRepuestos, obtenerResumenInventario, registrarMovimiento } from "../../services/inventarioApi";

function money(value) { return Number(value || 0).toLocaleString("es-CL", { style: "currency", currency: "CLP", maximumFractionDigits: 0 }); }
export default function InventarioPage() {
 const navigate=useNavigate(); const [items,setItems]=useState([]); const [summary,setSummary]=useState(null); const [query,setQuery]=useState(""); const [selected,setSelected]=useState(null); const [movement,setMovement]=useState({tipo:"ENTRADA",cantidad:1,motivo:"",referencia:""}); const [notice,setNotice]=useState(null);
 async function load(){ try { const [list,res]=await Promise.all([obtenerRepuestos(),obtenerResumenInventario()]); setItems(list||[]); setSummary(res); } catch(e){ setNotice({severity:"error",message:"No fue posible cargar el inventario."}); } }
 useEffect(()=>{load();},[]);
 const filtered=useMemo(()=>items.filter(i=>`${i.codigo} ${i.nombre}`.toLowerCase().includes(query.toLowerCase())),[items,query]);
 async function saveMovement(){ try { await registrarMovimiento(selected.id,{...movement,cantidad:Number(movement.cantidad)}); setSelected(null); setMovement({tipo:"ENTRADA",cantidad:1,motivo:"",referencia:""}); setNotice({severity:"success",message:"Movimiento registrado correctamente."}); await load(); } catch(e){ setNotice({severity:"error",message:e?.response?.data?.error?.message||e?.response?.data?.detail||"No fue posible registrar el movimiento."}); } }
 return <Box>
  <Stack direction={{xs:"column",md:"row"}} justifyContent="space-between" gap={2} mb={3}><Box><Typography variant="h4" fontWeight={700}>Inventario inteligente</Typography><Typography color="text.secondary">Stock, alertas y trazabilidad de movimientos.</Typography></Box><Button variant="contained" startIcon={<AddIcon/>} onClick={()=>navigate("/inventario/nuevo")}>Nuevo repuesto</Button></Stack>
  {notice&&<Alert severity={notice.severity} sx={{mb:2}} onClose={()=>setNotice(null)}>{notice.message}</Alert>}
  <Box sx={{display:"grid",gridTemplateColumns:{xs:"1fr",md:"repeat(4,1fr)"},gap:2,mb:3}}>
   {[['Productos',summary?.total_productos||0],['Stock crítico',summary?.productos_criticos||0],['Sin stock',summary?.productos_sin_stock||0],['Valorización',money(summary?.valorizacion)]].map(([label,value])=><Card key={label}><CardContent><Typography color="text.secondary">{label}</Typography><Typography variant="h5" fontWeight={700}>{value}</Typography></CardContent></Card>)}
  </Box>
  <TextField fullWidth label="Buscar por código o nombre" value={query} onChange={e=>setQuery(e.target.value)} sx={{mb:2}}/>
  <InventarioTable repuestos={filtered} actualizar={load} onMovement={setSelected}/>
  <Dialog open={Boolean(selected)} onClose={()=>setSelected(null)} fullWidth maxWidth="sm"><DialogTitle>Movimiento · {selected?.nombre}</DialogTitle><DialogContent><Stack gap={2} mt={1}><TextField select SelectProps={{native:true}} label="Tipo" value={movement.tipo} onChange={e=>setMovement({...movement,tipo:e.target.value})}><option value="ENTRADA">Entrada</option><option value="SALIDA">Salida</option><option value="AJUSTE">Ajuste de stock</option></TextField><TextField type="number" label={movement.tipo==='AJUSTE'?'Nuevo stock':'Cantidad'} value={movement.cantidad} onChange={e=>setMovement({...movement,cantidad:e.target.value})}/><TextField label="Motivo" value={movement.motivo} onChange={e=>setMovement({...movement,motivo:e.target.value})}/><TextField label="Referencia" value={movement.referencia} onChange={e=>setMovement({...movement,referencia:e.target.value})}/></Stack></DialogContent><DialogActions><Button onClick={()=>setSelected(null)}>Cancelar</Button><Button variant="contained" startIcon={<SwapVertIcon/>} disabled={movement.motivo.trim().length<3} onClick={saveMovement}>Registrar</Button></DialogActions></Dialog>
 </Box>;
}
