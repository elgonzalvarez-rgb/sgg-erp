import { useEffect, useState } from "react";
import { Alert, Card, CardContent, Chip, LinearProgress, Stack, Typography } from "@mui/material";
import { obtenerPreparacionPro } from "../../api/systemHealthApi";
export default function PreparacionProPage(){
 const [data,setData]=useState(null); const [error,setError]=useState("");
 useEffect(()=>{obtenerPreparacionPro().then(setData).catch(()=>setError("No fue posible ejecutar el diagnóstico Pro."));},[]);
 if(error)return <Alert severity="error">{error}</Alert>; if(!data)return <LinearProgress/>;
 return <Stack spacing={3}><div><Typography variant="h4" fontWeight={800}>Preparación Pro RC</Typography><Typography color="text.secondary">Controles previos al piloto y al despliegue en VPS.</Typography></div>
 <Card><CardContent><Typography variant="h2" fontWeight={800}>{data.score}%</Typography><LinearProgress variant="determinate" value={data.score}/><Alert sx={{mt:2}} severity={data.ready_for_pilot?"success":"warning"}>{data.ready_for_pilot?"Controles críticos listos para piloto.":"Hay controles críticos pendientes."}</Alert></CardContent></Card>
 {data.checks.map(c=><Card key={c.key}><CardContent><Stack direction="row" justifyContent="space-between"><div><Typography fontWeight={700}>{c.label}</Typography><Typography variant="body2" color="text.secondary">{c.critical?"Control crítico":"Control recomendado"}</Typography></div><Chip color={c.ok?"success":"warning"} label={c.ok?"Cumple":"Pendiente"}/></Stack></CardContent></Card>)}</Stack>;
}
