import { useEffect, useState } from "react";
import { Alert, Box, Button, Card, CardContent, MenuItem, Stack, TextField, Typography } from "@mui/material";
import { obtenerClientes } from "../../api/clientesApi";
import { crearAccesoPortal, obtenerPortalCliente } from "../../api/commercialExperienceApi";

export default function PortalClientesPage() {
  const [clients, setClients] = useState([]); const [id, setId] = useState(""); const [snapshot, setSnapshot] = useState(null); const [link, setLink] = useState(""); const [notice, setNotice] = useState("");
  useEffect(() => { obtenerClientes().then((value) => setClients(Array.isArray(value) ? value : value?.data || [])).catch(() => setClients([])); }, []);
  async function load(clientId) { setId(clientId); setLink(""); setSnapshot(clientId ? await obtenerPortalCliente(clientId) : null); }
  async function createLink() { const access = await crearAccesoPortal({ cliente_id: Number(id), vigencia_horas: 168 }); const url = `${window.location.origin}${access.path}`; setLink(url); await navigator.clipboard?.writeText(url); setNotice("Enlace seguro copiado. Expira en 7 días."); }
  return <Stack spacing={3}><Box><Typography variant="h4" sx={{ fontWeight: 700 }}>Portal del cliente</Typography><Typography color="text.secondary">Entrega seguimiento de sus activos y OT mediante un enlace temporal firmado.</Typography></Box>
    <Card><CardContent><Stack gap={2}><TextField select label="Cliente" value={id} onChange={(e) => load(e.target.value)}>{clients.map((client) => <MenuItem key={client.id} value={client.id}>{client.nombre} · {client.rut}</MenuItem>)}</TextField><Button variant="contained" disabled={!id} onClick={createLink}>Generar acceso por 7 días</Button>{notice && <Alert severity="success">{notice}</Alert>}{link && <TextField fullWidth value={link} label="Enlace para enviar al cliente" InputProps={{ readOnly: true }}/>}</Stack></CardContent></Card>
    {snapshot && <Card><CardContent><Typography variant="h6">{snapshot.nombre}</Typography><Typography>{snapshot.vehiculos.length} activo(s) · {snapshot.ordenes.length} OT · {snapshot.cotizaciones.length} cotización(es)</Typography></CardContent></Card>}
  </Stack>;
}
