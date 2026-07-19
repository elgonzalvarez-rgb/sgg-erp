import { useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  Divider,
  List,
  ListItem,
  ListItemText,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import DownloadIcon from "@mui/icons-material/Download";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import FactCheckIcon from "@mui/icons-material/FactCheck";

import {
  descargarPlantilla,
  importarDatos,
} from "../../services/masterDataApi";

const STEPS = [
  "Descarga la plantilla oficial y lee primero la hoja INSTRUCCIONES.",
  "Completa CLIENTES, luego VEHICULOS y finalmente REPUESTOS.",
  "Selecciona el archivo y valida antes de confirmar.",
  "Corrige todas las filas informadas como rechazadas.",
  "Confirma la importación solo cuando la previsualización sea correcta.",
];

export default function ImportacionDatosPage() {
  const [file, setFile] = useState(null);
  const [mode, setMode] = useState("OMITIR");
  const [result, setResult] = useState(null);
  const [error, setError] = useState("");
  const [busy, setBusy] = useState(false);

  async function run(dryRun) {
    if (!file) return;
    setBusy(true);
    setError("");
    try {
      setResult(await importarDatos(file, mode, dryRun));
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          "No fue posible procesar el archivo.",
      );
    } finally {
      setBusy(false);
    }
  }

  return (
    <Box>
      <Typography variant="h4" mb={1}>
        Importación de datos maestros
      </Typography>
      <Typography color="text.secondary" mb={3}>
        Carga clientes, vehículos y repuestos con validación previa y la
        plantilla oficial SGG.
      </Typography>

      <Stack direction={{ xs: "column", lg: "row" }} gap={2} alignItems="stretch">
        <Card sx={{ flex: 1.2 }}>
          <CardContent>
            <Stack gap={2}>
              <Alert severity="info">
                La plantilla contiene una hoja INSTRUCCIONES con ejemplos y
                formatos admitidos. Las hojas de carga se descargan vacías.
              </Alert>
              <Button
                startIcon={<DownloadIcon />}
                variant="outlined"
                onClick={descargarPlantilla}
              >
                Descargar plantilla Excel actualizada
              </Button>
              <Button
                component="label"
                startIcon={<UploadFileIcon />}
                variant="outlined"
              >
                Seleccionar archivo .xlsx
                <input
                  hidden
                  type="file"
                  accept=".xlsx"
                  onChange={(event) => {
                    setFile(event.target.files?.[0] || null);
                    setResult(null);
                    setError("");
                  }}
                />
              </Button>
              {file && <Chip color="primary" label={file.name} />}
              <TextField
                select
                label="Tratamiento de duplicados"
                value={mode}
                onChange={(event) => setMode(event.target.value)}
                helperText={
                  mode === "OMITIR"
                    ? "Conserva los registros que ya existen en SGG."
                    : "Reemplaza campos existentes. Realiza un respaldo antes."
                }
              >
                <MenuItem value="OMITIR">Omitir existentes</MenuItem>
                <MenuItem value="ACTUALIZAR">Actualizar existentes</MenuItem>
              </TextField>
              {mode === "ACTUALIZAR" && (
                <Alert severity="warning">
                  Actualizar existentes puede modificar datos operativos. Usa
                  esta opción únicamente con un respaldo reciente.
                </Alert>
              )}
              <Stack direction={{ xs: "column", sm: "row" }} gap={2}>
                <Button
                  disabled={!file || busy}
                  variant="contained"
                  startIcon={<FactCheckIcon />}
                  onClick={() => run(true)}
                >
                  Validar y previsualizar
                </Button>
                <Button
                  disabled={!file || busy || !result || !result.dry_run}
                  color="success"
                  variant="contained"
                  onClick={() => run(false)}
                >
                  Confirmar importación
                </Button>
              </Stack>
              {error && <Alert severity="error">{error}</Alert>}
              {result && (
                <Alert severity={result.issues?.length ? "warning" : "success"}>
                  {result.dry_run ? "Previsualización" : "Importación"}: {" "}
                  {['clientes', 'vehiculos', 'repuestos']
                    .map(
                      (key) =>
                        `${key}: ${result[key].created} nuevos, ${result[key].updated} actualizados, ${result[key].skipped} omitidos, ${result[key].rejected} rechazados`,
                    )
                    .join(" | ")}
                </Alert>
              )}
              {result?.issues?.slice(0, 20).map((issue, index) => (
                <Alert key={`${issue.sheet}-${issue.row}-${index}`} severity="error">
                  {issue.sheet} fila {issue.row}: {issue.message}
                </Alert>
              ))}
            </Stack>
          </CardContent>
        </Card>

        <Card sx={{ flex: 0.8 }}>
          <CardContent>
            <Typography variant="h6" fontWeight={800}>
              Instructivo rápido
            </Typography>
            <Typography color="text.secondary" mt={0.5}>
              Sigue el orden para mantener correctamente las relaciones entre
              clientes y vehículos.
            </Typography>
            <Divider sx={{ my: 2 }} />
            <List disablePadding>
              {STEPS.map((step, index) => (
                <ListItem key={step} disableGutters alignItems="flex-start">
                  <Chip label={index + 1} size="small" color="primary" sx={{ mr: 1.5 }} />
                  <ListItemText primary={step} />
                </ListItem>
              ))}
            </List>
          </CardContent>
        </Card>
      </Stack>
    </Box>
  );
}
