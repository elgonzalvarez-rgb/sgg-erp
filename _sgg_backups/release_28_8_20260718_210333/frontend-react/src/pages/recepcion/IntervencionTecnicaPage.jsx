import { useEffect, useMemo, useState } from "react";
import {
  Alert, Autocomplete, Box, Button, Card, CardContent, CircularProgress,
  MenuItem, Stack, TextField, Typography,
} from "@mui/material";
import CameraAltIcon from "@mui/icons-material/CameraAlt";
import PlayArrowIcon from "@mui/icons-material/PlayArrow";
import { useNavigate } from "react-router-dom";
import { crearRecepcion, listarClientes, listarVehiculos } from "../../api/receptionsApi";
import { subirFotoRecepcion } from "../../api/receptionPhotosApi";

const VEHICLE_CHECKS = ["Luces", "Frenos", "Dirección", "Neumáticos", "Fugas visibles", "Niveles"];
const CENTRAL_CHECKS = ["Fugas de aceite", "Presión", "Aceite", "Filtros", "Mangueras", "Motor/Bomba", "Tablero", "Ruidos", "Limpieza"];
const STATES = [
  ["BUENO", "Conforme"],
  ["OBSERVACION", "Con observación"],
  ["NO_APLICA", "No aplica"],
];

const errorText = (error) => error?.response?.data?.error?.message
  || error?.response?.data?.detail || "No fue posible iniciar la intervención.";

export default function IntervencionTecnicaPage() {
  const navigate = useNavigate();
  const [clients, setClients] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [client, setClient] = useState(null);
  const [vehicle, setVehicle] = useState(null);
  const [reason, setReason] = useState("");
  const [damage, setDamage] = useState("");
  const [notes, setNotes] = useState("");
  const [photos, setPhotos] = useState([]);
  const [checks, setChecks] = useState({});
  const [busy, setBusy] = useState(false);
  const [error, setError] = useState("");

  useEffect(() => {
    Promise.all([listarClientes(), listarVehiculos()])
      .then(([clientData, vehicleData]) => {
        setClients(Array.isArray(clientData) ? clientData : []);
        setVehicles(Array.isArray(vehicleData) ? vehicleData : []);
      })
      .catch((requestError) => setError(errorText(requestError)));
  }, []);

  const clientVehicles = useMemo(
    () => vehicles.filter((item) => !client || item.cliente_id === client.id),
    [vehicles, client],
  );
  const hydraulic = vehicle?.tipo_vehiculo === "CENTRAL_HIDRAULICA";
  const checklist = hydraulic ? CENTRAL_CHECKS : VEHICLE_CHECKS;

  async function start() {
    if (!client || !vehicle || reason.trim().length < 5) {
      setError("Selecciona cliente y equipo e informa el motivo de la intervención.");
      return;
    }
    setBusy(true); setError("");
    try {
      const reception = await crearRecepcion({
        cliente_id: client.id,
        vehiculo_id: vehicle.id,
        prioridad: "NORMAL",
        motivo_ingreso: reason.trim(),
        kilometraje: hydraulic ? null : Number(vehicle.kilometraje || 0),
        horometro: null,
        nivel_combustible: hydraulic ? null : "1/2",
        observaciones: notes.trim() || null,
        danos_visibles: damage.trim() || null,
        generar_ot: true,
        accesorios: [],
        checklist: checklist.map((name, index) => ({
          codigo: `INICIAL_${index + 1}`,
          nombre: name,
          estado: checks[name] || "NO_APLICA",
          comentario: null,
        })),
      });
      for (const file of photos) {
        await subirFotoRecepcion(reception.id, file, "Estado inicial del equipo");
      }
      const orderId = reception.orden_trabajo_id || reception.orden_trabajo?.id;
      navigate(`/ot/${orderId}`, { replace: true });
    } catch (requestError) {
      setError(errorText(requestError));
    } finally { setBusy(false); }
  }

  return (
    <Stack spacing={2.25} sx={{ maxWidth: 900, mx: "auto", pb: 10 }}>
      <Box>
        <Typography variant="overline">Primer contacto con el activo</Typography>
        <Typography variant="h4" fontWeight={900}>Nueva intervención</Typography>
        <Typography color="text.secondary">Registra el estado inicial. SGG creará, asignará e iniciará la OT automáticamente.</Typography>
      </Box>
      {error && <Alert severity="error" onClose={() => setError("")}>{String(error)}</Alert>}

      <Card variant="outlined"><CardContent><Stack spacing={2}>
        <Typography variant="h6">1. Identificación</Typography>
        <Autocomplete options={clients} value={client} onChange={(_, value) => { setClient(value); setVehicle(null); }} getOptionLabel={(item) => `${item.nombre || "Cliente"}${item.rut ? ` · ${item.rut}` : ""}`} renderInput={(params) => <TextField {...params} label="Cliente propietario" required />} />
        <Autocomplete options={clientVehicles} value={vehicle} onChange={(_, value) => { setVehicle(value); setChecks({}); }} getOptionLabel={(item) => `${item.patente || "Equipo"} · ${item.marca || ""} ${item.modelo || ""}`} renderInput={(params) => <TextField {...params} label="Vehículo o equipo" required />} />
        <TextField label="Motivo de la intervención" required multiline minRows={2} value={reason} onChange={(event) => setReason(event.target.value)} />
      </Stack></CardContent></Card>

      {vehicle && <Card variant="outlined"><CardContent><Stack spacing={1.5}>
        <Typography variant="h6">2. Recepción inteligente</Typography>
        <Typography color="text.secondary">Estado inicial observado antes de intervenir.</Typography>
        {checklist.map((name) => <TextField key={name} select label={name} value={checks[name] || "NO_APLICA"} onChange={(event) => setChecks((current) => ({ ...current, [name]: event.target.value }))}>{STATES.map(([value, label]) => <MenuItem key={value} value={value}>{label}</MenuItem>)}</TextField>)}
        <TextField label="Daños o anomalías visibles" multiline minRows={2} value={damage} onChange={(event) => setDamage(event.target.value)} />
        <TextField label="Observaciones iniciales" multiline minRows={2} value={notes} onChange={(event) => setNotes(event.target.value)} />
      </Stack></CardContent></Card>}

      {vehicle && <Card variant="outlined"><CardContent><Stack spacing={1.5}>
        <Typography variant="h6">3. Fotografías iniciales</Typography>
        <Button component="label" variant="outlined" startIcon={<CameraAltIcon />}>
          Tomar o elegir fotografías
          <input hidden type="file" accept="image/jpeg,image/png,image/webp" capture="environment" multiple onChange={(event) => setPhotos(Array.from(event.target.files || []))} />
        </Button>
        <Typography color="text.secondary">{photos.length ? `${photos.length} fotografía(s) preparada(s)` : "Agrega evidencia del estado inicial del activo."}</Typography>
      </Stack></CardContent></Card>}

      <Box sx={{ position: "sticky", bottom: 72, zIndex: 5, bgcolor: "background.default", p: 1, borderRadius: 2 }}>
        <Button fullWidth size="large" variant="contained" startIcon={busy ? <CircularProgress size={20} color="inherit" /> : <PlayArrowIcon />} disabled={busy || !vehicle || reason.trim().length < 5} onClick={start}>
          Guardar recepción e iniciar trabajo
        </Button>
      </Box>
    </Stack>
  );
}
