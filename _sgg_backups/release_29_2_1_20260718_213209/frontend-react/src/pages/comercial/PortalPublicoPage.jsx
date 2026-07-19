import { useEffect, useState } from "react";
import { Alert, Box, Card, CardContent, Chip, Container, Stack, Typography } from "@mui/material";
import { useSearchParams } from "react-router-dom";
import { abrirPortalPublico } from "../../api/commercialExperienceApi";

export default function PortalPublicoPage() {
  const [params] = useSearchParams(); const [data, setData] = useState(null); const [error, setError] = useState("");
  useEffect(() => { const token = params.get("token"); if (!token) { setError("Falta el enlace de acceso."); return; } abrirPortalPublico(token).then(setData).catch(() => setError("El enlace es inválido o expiró. Solicita uno nuevo.")); }, [params]);
  return <Box sx={{ minHeight: "100vh", bgcolor: "background.default", py: 4 }}><Container maxWidth="md"><Stack spacing={3}><Typography variant="h4" sx={{ fontWeight: 800 }}>SGG · Portal del cliente</Typography>{error && <Alert severity="error">{error}</Alert>}{data && <><Card><CardContent><Typography variant="h5">Hola, {data.nombre}</Typography><Typography color="text.secondary">Seguimiento seguro de activos y trabajos.</Typography></CardContent></Card><Typography variant="h6">Órdenes de trabajo</Typography>{data.ordenes.map((order) => <Card key={order.id}><CardContent><Stack direction="row" sx={{ justifyContent: "space-between" }}><Typography sx={{ fontWeight: 700 }}>{order.numero_ot || `OT ${order.id}`}</Typography><Chip label={order.estado || "En proceso"}/></Stack></CardContent></Card>)}</>}</Stack></Container></Box>;
}
