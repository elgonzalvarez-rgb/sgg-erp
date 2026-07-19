import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Autocomplete,
  Box,
  Button,
  Card,
  CardContent,
  Checkbox,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  FormControl,
  FormControlLabel,
  Grid,
  IconButton,
  InputLabel,
  LinearProgress,
  MenuItem,
  Paper,
  Radio,
  RadioGroup,
  Select,
  Snackbar,
  Stack,
  Step,
  StepLabel,
  Stepper,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Tooltip,
  Typography,
} from "@mui/material";

import AddIcon from "@mui/icons-material/Add";
import AssignmentTurnedInIcon from "@mui/icons-material/AssignmentTurnedIn";
import CheckCircleIcon from "@mui/icons-material/CheckCircle";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import FactCheckIcon from "@mui/icons-material/FactCheck";
import RefreshIcon from "@mui/icons-material/Refresh";
import VisibilityIcon from "@mui/icons-material/Visibility";

import {
  crearRecepcion,
  listarClientes,
  listarRecepciones,
  listarVehiculos,
} from "../../api/receptionsApi";

const CHECKLIST_BASE = [
  ["LUCES", "Luces"],
  ["BOCINA", "Bocina"],
  ["FRENOS", "Frenos"],
  ["DIRECCION", "Dirección"],
  ["NEUMATICOS", "Neumáticos"],
  ["LIMPIAPARABRISAS", "Limpiaparabrisas"],
  ["BATERIA", "Batería"],
  ["FUGAS", "Fugas visibles"],
  ["CARROCERIA", "Carrocería"],
  ["NIVELES", "Niveles de fluidos"],
];

const CENTRAL_CHECKLIST = [
  ["FUGAS", "Fugas de aceite"],
  ["PRESION", "Presión de trabajo"],
  ["ACEITE", "Nivel y condición del aceite"],
  ["FILTROS", "Estado de filtros"],
  ["MANGUERAS", "Mangueras y conexiones"],
  ["TEMPERATURA", "Temperatura de operación"],
  ["MOTOR_BOMBA", "Motor y bomba"],
  ["TABLERO", "Tablero eléctrico y protecciones"],
  ["RUIDOS", "Ruidos o vibraciones anormales"],
  ["LIMPIEZA", "Limpieza general del equipo"],
];

const ACCESSORIES_BASE = [
  "Llave de ruedas",
  "Gata",
  "Triángulos",
  "Extintor",
  "Chaleco reflectante",
  "Radio",
  "GPS",
  "Documentación",
];

const EMPTY_FORM = {
  cliente_id: "",
  vehiculo_id: "",
  prioridad: "NORMAL",
  motivo_ingreso: "",
  kilometraje: "",
  horometro: "",
  nivel_combustible: "1/2",
  observaciones: "",
  danos_visibles: "",
  generar_ot: true,
};

function createChecklist(isHydraulic = false) {
  return (isHydraulic ? CENTRAL_CHECKLIST : CHECKLIST_BASE).map(([codigo, nombre]) => ({
    codigo,
    nombre,
    estado: "NO_APLICA",
    comentario: "",
  }));
}

function createAccessories() {
  return ACCESSORIES_BASE.map((nombre) => ({
    nombre,
    entregado: false,
    observacion: "",
  }));
}

function normalizeList(value) {
  if (Array.isArray(value)) {
    return value;
  }

  if (Array.isArray(value?.items)) {
    return value.items;
  }

  if (Array.isArray(value?.data)) {
    return value.data;
  }

  if (Array.isArray(value?.results)) {
    return value.results;
  }

  return [];
}

function safeText(value, fallback = "") {
  if (typeof value === "string") {
    return value;
  }

  if (typeof value === "number" || typeof value === "boolean") {
    return String(value);
  }

  return fallback;
}

function apiMessage(error, fallback) {
  const message = error?.response?.data?.error?.message;

  if (typeof message === "string" && message.trim()) {
    return message;
  }

  const detail = error?.response?.data?.detail;

  if (typeof detail === "string" && detail.trim()) {
    return detail;
  }

  if (Array.isArray(detail)) {
    const messages = detail
      .map((item) => {
        const location = Array.isArray(item?.loc)
          ? item.loc
              .filter((part) => part !== "body")
              .join(".")
          : "";

        const itemMessage =
          typeof item?.msg === "string"
            ? item.msg
            : "Dato inválido";

        return location
          ? `${location}: ${itemMessage}`
          : itemMessage;
      })
      .filter(Boolean);

    if (messages.length > 0) {
      return messages.join(" · ");
    }
  }

  if (typeof error?.message === "string" && error.message.trim()) {
    return error.message;
  }

  return fallback;
}

function formatDate(value) {
  if (!value) {
    return "—";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "—";
  }

  return date.toLocaleString("es-CL");
}

function statusLabel(value) {
  const labels = {
    RECEIVED: "Recibida",
    WORK_ORDER_GENERATED: "OT generada",
    CANCELLED: "Cancelada",
  };

  return labels[value] || value || "—";
}

function priorityLabel(value) {
  const labels = {
    NORMAL: "Normal",
    MEDIUM: "Media",
    HIGH: "Alta",
    CRITICAL: "Crítica",
  };

  return labels[value] || value || "—";
}

function priorityColor(value) {
  const colors = {
    NORMAL: "success",
    MEDIUM: "warning",
    HIGH: "warning",
    CRITICAL: "error",
  };

  return colors[value] || "default";
}

function clientLabel(option) {
  if (!option) {
    return "";
  }

  const nombre = safeText(option.nombre, "Cliente");
  const rut = safeText(option.rut);

  return rut ? `${nombre} · ${rut}` : nombre;
}

function vehicleLabel(option) {
  if (!option) {
    return "";
  }

  const patente = safeText(option.patente, "Sin patente");
  const marca = safeText(option.marca);
  const modelo = safeText(option.modelo);
  const descripcion = `${marca} ${modelo}`.trim();

  return descripcion ? `${patente} · ${descripcion}` : patente;
}

export default function RecepcionPage() {
  const [tab, setTab] = useState("new");

  const [clients, setClients] = useState([]);
  const [vehicles, setVehicles] = useState([]);
  const [receptions, setReceptions] = useState([]);

  const [loadingCatalogs, setLoadingCatalogs] = useState(true);
  const [loadingList, setLoadingList] = useState(true);
  const [saving, setSaving] = useState(false);

  const [form, setForm] = useState(EMPTY_FORM);
  const [checklist, setChecklist] = useState(createChecklist);
  const [accessories, setAccessories] = useState(createAccessories);

  const [result, setResult] = useState(null);
  const [detail, setDetail] = useState(null);

  const [notice, setNotice] = useState({
    open: false,
    severity: "success",
    message: "",
  });

  const showNotice = useCallback((severity, message) => {
    setNotice({
      open: true,
      severity,
      message: safeText(message, "Ocurrió un error."),
    });
  }, []);

  const loadCatalogs = useCallback(async () => {
    setLoadingCatalogs(true);

    try {
      const [clientsResult, vehiclesResult] =
        await Promise.allSettled([
          listarClientes(),
          listarVehiculos(),
        ]);

      if (clientsResult.status === "fulfilled") {
        setClients(normalizeList(clientsResult.value));
      } else {
        setClients([]);

        showNotice(
          "error",
          apiMessage(
            clientsResult.reason,
            "No fue posible cargar los clientes.",
          ),
        );
      }

      if (vehiclesResult.status === "fulfilled") {
        setVehicles(normalizeList(vehiclesResult.value));
      } else {
        setVehicles([]);

        showNotice(
          "error",
          apiMessage(
            vehiclesResult.reason,
            "No fue posible cargar los vehículos y equipos.",
          ),
        );
      }
    } finally {
      setLoadingCatalogs(false);
    }
  }, [showNotice]);

  const loadReceptions = useCallback(async () => {
    setLoadingList(true);

    try {
      const data = await listarRecepciones({
        limit: 100,
      });

      setReceptions(normalizeList(data));
    } catch (error) {
      setReceptions([]);

      showNotice(
        "error",
        apiMessage(
          error,
          "No fue posible cargar las recepciones.",
        ),
      );
    } finally {
      setLoadingList(false);
    }
  }, [showNotice]);

  useEffect(() => {
    loadCatalogs();
    loadReceptions();
  }, [loadCatalogs, loadReceptions]);

  const selectedClient = useMemo(() => {
    return (
      clients.find(
        (item) => item.id === Number(form.cliente_id),
      ) || null
    );
  }, [clients, form.cliente_id]);

  const availableVehicles = useMemo(() => {
    if (!form.cliente_id) {
      return [];
    }

    return vehicles.filter(
      (item) =>
        Number(item.cliente_id) ===
        Number(form.cliente_id),
    );
  }, [vehicles, form.cliente_id]);

  const selectedVehicle = useMemo(() => {
    return (
      vehicles.find(
        (item) => item.id === Number(form.vehiculo_id),
      ) || null
    );
  }, [vehicles, form.vehiculo_id]);

  function resetForm() {
    setForm({
      ...EMPTY_FORM,
    });

    setChecklist(createChecklist());
    setAccessories(createAccessories());
  }

  function startNewReception() {
    setTab("new");
    resetForm();
    setResult(null);
    setDetail(null);

    window.scrollTo({
      top: 0,
      behavior: "smooth",
    });

    showNotice(
      "info",
      "Formulario preparado para una nueva recepción.",
    );
  }

  function updateChecklist(index, patch) {
    setChecklist((current) =>
      current.map((item, itemIndex) =>
        itemIndex === index
          ? {
              ...item,
              ...patch,
            }
          : item,
      ),
    );
  }

  function updateAccessory(index, patch) {
    setAccessories((current) =>
      current.map((item, itemIndex) =>
        itemIndex === index
          ? {
              ...item,
              ...patch,
            }
          : item,
      ),
    );
  }

  function validateForm() {
    if (!form.cliente_id) {
      return "Selecciona un cliente.";
    }

    if (!form.vehiculo_id) {
      return "Selecciona un vehículo o equipo.";
    }

    if (form.motivo_ingreso.trim().length < 5) {
      return "Describe el motivo de ingreso.";
    }

    const isHydraulic = selectedVehicle?.tipo_vehiculo === "CENTRAL_HIDRAULICA";
    if (!isHydraulic && form.kilometraje === "") {
      return "Informa el kilometraje del vehículo o camión.";
    }

    const lecturaActual = Number(
      selectedVehicle?.kilometraje || 0,
    );

    const lecturaIngresada = isHydraulic ? "" : form.kilometraje;

    if (
      lecturaIngresada !== "" &&
      Number(lecturaIngresada) < lecturaActual
    ) {
      return `${isHydraulic ? "El horómetro" : "El kilometraje"} no puede ser menor a ${lecturaActual.toLocaleString(
        "es-CL",
      )}.`;
    }

    return null;
  }

  async function saveReception() {
    const validationError = validateForm();

    if (validationError) {
      showNotice("warning", validationError);
      return;
    }

    const invalidChecklistItem = checklist.find(
      (item) =>
        ![
          "BUENO",
          "OBSERVACION",
          "MALO",
          "NO_APLICA",
        ].includes(item.estado),
    );

    if (invalidChecklistItem) {
      showNotice(
        "warning",
        `Estado inválido en ${invalidChecklistItem.nombre}.`,
      );
      return;
    }

    const missingComment = checklist.find(
      (item) => ["OBSERVACION", "MALO"].includes(item.estado) && !item.comentario.trim(),
    );

    if (missingComment) {
      showNotice("warning", `Debes ingresar un comentario para ${missingComment.nombre}.`);
      return;
    }

    const naCount = checklist.filter((item) => item.estado === "NO_APLICA").length;
    if (naCount > 0 && !window.confirm(`La inspección contiene ${naCount} elemento(s) marcado(s) como N/A. ¿Deseas continuar?`)) {
      return;
    }

    setSaving(true);
    let payload = null;

    try {
      payload = {
        cliente_id: Number(form.cliente_id),
        vehiculo_id: Number(form.vehiculo_id),
        prioridad: form.prioridad,
        motivo_ingreso: form.motivo_ingreso.trim(),

        kilometraje:
          form.kilometraje === ""
            ? null
            : Number(form.kilometraje),

        horometro:
          form.horometro === ""
            ? null
            : Number(form.horometro),

        nivel_combustible:
          form.nivel_combustible || null,

        observaciones:
          form.observaciones.trim() || null,

        danos_visibles:
          form.danos_visibles.trim() || null,

        checklist: checklist.map((item) => ({
          codigo: item.codigo,
          nombre: item.nombre,
          estado: item.estado,
          comentario:
            item.comentario.trim() || null,
        })),

        accesorios: accessories.map((item) => ({
          nombre: item.nombre,
          entregado: item.entregado,
          observacion:
            item.observacion.trim() || null,
        })),

        generar_ot: form.generar_ot,
      };

      const created = await crearRecepcion(payload);

      setResult(created);

      showNotice(
        "success",
        `${safeText(
          created?.numero,
          "Recepción",
        )} creada correctamente.`,
      );

      resetForm();
      await loadReceptions();
    } catch (error) {
      console.error(
        "Error al guardar recepción",
        {
          payload,
          response:
            error?.response?.data ?? null,
          status:
            error?.response?.status ?? null,
        },
      );

      showNotice(
        "error",
        apiMessage(
          error,
          "No fue posible guardar la recepción.",
        ),
      );
    } finally {
      setSaving(false);
    }
  }

  return (
    <Box>
      <Stack
        sx={{
          flexDirection: {
            xs: "column",
            md: "row",
          },
          justifyContent: "space-between",
          alignItems: {
            xs: "stretch",
            md: "center",
          },
          gap: 2,
          mb: 3,
        }}
      >
        <Box>
          <Typography
            variant="h4"
            sx={{
              fontWeight: 700,
            }}
          >
            Recepción Inteligente
          </Typography>

          <Typography color="text.secondary">
            Registra el ingreso, inspecciona el activo y
            genera la orden de trabajo.
          </Typography>
        </Box>

        <Stack
          sx={{
            flexDirection: "row",
            flexWrap: "wrap",
            gap: 1,
          }}
        >
          <Button
            variant={
              tab === "new"
                ? "contained"
                : "outlined"
            }
            onClick={startNewReception}
            startIcon={<AddIcon />}
          >
            Nueva recepción
          </Button>

          <Button
            variant={
              tab === "list"
                ? "contained"
                : "outlined"
            }
            onClick={() => setTab("list")}
            startIcon={<FactCheckIcon />}
          >
            Historial
          </Button>
        </Stack>
      </Stack>

      {tab === "new" ? (
        <Stack
          sx={{
            gap: 3,
          }}
        >
          <Stepper
            activeStep={0}
            alternativeLabel
          >
            {[
              "Cliente y vehículo/equipo",
              "Inspección",
              "Generación de OT",
            ].map((label) => (
              <Step key={label}>
                <StepLabel>{label}</StepLabel>
              </Step>
            ))}
          </Stepper>

          {loadingCatalogs && <LinearProgress />}

          <Card>
            <CardContent>
              <Stack
                direction="row"
                gap={1.25}
                sx={{ alignItems: "center",  mb: 2 }}
              >
                <Box
                  sx={{
                    width: 32,
                    height: 32,
                    borderRadius: "50%",
                    display: "grid",
                    placeItems: "center",
                    bgcolor: "primary.main",
                    color: "primary.contrastText",
                    fontWeight: 800,
                    flexShrink: 0,
                  }}
                >
                  1
                </Box>

                <Box>
                  <Typography variant="h6">
                    Cliente y vehículo/equipo
                  </Typography>

                  <Typography
                    variant="body2"
                    color="text.secondary"
                  >
                    Identifica al cliente y el activo que ingresa al taller.
                  </Typography>
                </Box>
              </Stack>

              <Divider sx={{ mb: 3 }} />

              <Grid
                container
                spacing={2}
              >
                <Grid
                  size={{
                    xs: 12,
                    lg: 6,
                  }}
                >
                  <Autocomplete
                    options={clients}
                    value={selectedClient}
                    loading={loadingCatalogs}
                    getOptionLabel={clientLabel}
                    isOptionEqualToValue={(
                      option,
                      value,
                    ) =>
                      option?.id === value?.id
                    }
                    onChange={(_, value) => {
                      setForm((current) => ({
                        ...current,
                        cliente_id:
                          value?.id || "",
                        vehiculo_id: "",
                        kilometraje: "",
                        horometro: "",
                        nivel_combustible: "1/2",
                      }));
                      setChecklist(createChecklist());
                      setAccessories(createAccessories());
                    }}
                    renderInput={(params) => (
                      <TextField
                        {...params}
                        fullWidth
                        required
                        label="Buscar cliente"
                        placeholder="Nombre o RUT"
                      />
                    )}
                  />
                </Grid>

                <Grid
                  size={{
                    xs: 12,
                    lg: 6,
                  }}
                >
                  <Autocomplete
                    disabled={!form.cliente_id}
                    options={availableVehicles}
                    value={selectedVehicle}
                    loading={loadingCatalogs}
                    getOptionLabel={vehicleLabel}
                    isOptionEqualToValue={(
                      option,
                      value,
                    ) =>
                      option?.id === value?.id
                    }
                    onChange={(_, value) => {
                      const isCentral = value?.tipo_vehiculo === "CENTRAL_HIDRAULICA";
                      setForm((current) => ({
                        ...current,
                        vehiculo_id:
                          value?.id || "",
                        kilometraje: value?.tipo_vehiculo === "CENTRAL_HIDRAULICA" ? "" : value?.kilometraje ?? "",
                        horometro: "",
                        nivel_combustible: isCentral ? "" : "1/2",
                      }));
                      setChecklist(createChecklist(isCentral));
                      setAccessories(isCentral ? [] : createAccessories());
                    }}
                    renderInput={(params) => (
                      <TextField
                        {...params}
                        fullWidth
                        required
                        label="Buscar vehículo, equipo o patente"
                        placeholder="Patente/Equipo, marca o modelo"
                      />
                    )}
                  />
                </Grid>

                {selectedVehicle && (
                  <Grid
                    size={{
                      xs: 12,
                    }}
                  >
                    <Alert
                      icon={<DirectionsCarIcon />}
                      severity="info"
                    >
                      {safeText(
                        selectedVehicle.marca,
                      )}{" "}
                      {safeText(
                        selectedVehicle.modelo,
                      )}{" "}
                      ·{" "}
                      {safeText(
                        selectedVehicle.anio,
                        "Año sin registrar",
                      )}{" "}
                      · {selectedVehicle.tipo_vehiculo === "CENTRAL_HIDRAULICA"
                        ? `Próxima visita: ${selectedVehicle.proxima_visita || "por programar"}`
                        : `Kilometraje registrado: ${Number(selectedVehicle.kilometraje || 0).toLocaleString("es-CL")} km`}
                    </Alert>
                  </Grid>
                )}

                {selectedVehicle?.tipo_vehiculo !== "CENTRAL_HIDRAULICA" && <Grid
                  size={{
                    xs: 12,
                    sm: 6,
                    lg: 3,
                  }}
                >
                  <TextField
                    fullWidth
                    label="Kilometraje"
                    type="number"
                    value={form.kilometraje}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        kilometraje:
                          event.target.value,
                      }))
                    }
                    slotProps={{
                      htmlInput: {
                        min: 0,
                      },
                    }}
                  />
                </Grid>}

                <Grid
                  size={{
                    xs: 12,
                    sm: 6,
                    lg: 3,
                  }}
                >
                  <FormControl fullWidth>
                    <InputLabel id="priority-label">
                      Prioridad
                    </InputLabel>

                    <Select
                      labelId="priority-label"
                      value={form.prioridad}
                      label="Prioridad"
                      onChange={(event) =>
                        setForm((current) => ({
                          ...current,
                          prioridad:
                            event.target.value,
                        }))
                      }
                    >
                      <MenuItem value="NORMAL">
                        Normal
                      </MenuItem>

                      <MenuItem value="MEDIA">
                        Media
                      </MenuItem>

                      <MenuItem value="ALTA">
                        Alta
                      </MenuItem>

                      <MenuItem value="CRITICA">
                        Crítica
                      </MenuItem>
                    </Select>
                  </FormControl>
                </Grid>

                {selectedVehicle?.tipo_vehiculo !== "CENTRAL_HIDRAULICA" && <Grid
                  size={{
                    xs: 12,
                    sm: 6,
                    lg: 3,
                  }}
                >
                  <FormControl fullWidth>
                    <InputLabel id="fuel-label">
                      Nivel de combustible
                    </InputLabel>

                    <Select
                      labelId="fuel-label"
                      value={
                        form.nivel_combustible
                      }
                      label="Nivel de combustible"
                      onChange={(event) =>
                        setForm((current) => ({
                          ...current,
                          nivel_combustible:
                            event.target.value,
                        }))
                      }
                    >
                      <MenuItem value="VACIO">
                        Vacío
                      </MenuItem>

                      <MenuItem value="1/4">
                        1/4
                      </MenuItem>

                      <MenuItem value="1/2">
                        1/2
                      </MenuItem>

                      <MenuItem value="3/4">
                        3/4
                      </MenuItem>

                      <MenuItem value="LLENO">
                        Lleno
                      </MenuItem>
                    </Select>
                  </FormControl>
                </Grid>}

                <Grid
                  size={{
                    xs: 12,
                  }}
                >
                  <TextField
                    fullWidth
                    required
                    multiline
                    minRows={3}
                    label="Motivo de ingreso"
                    value={form.motivo_ingreso}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        motivo_ingreso:
                          event.target.value,
                      }))
                    }
                  />
                </Grid>

                <Grid
                  size={{
                    xs: 12,
                    md: 6,
                  }}
                >
                  <TextField
                    fullWidth
                    multiline
                    minRows={3}
                    label="Daños visibles"
                    value={form.danos_visibles}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        danos_visibles:
                          event.target.value,
                      }))
                    }
                  />
                </Grid>

                <Grid
                  size={{
                    xs: 12,
                    md: 6,
                  }}
                >
                  <TextField
                    fullWidth
                    multiline
                    minRows={3}
                    label="Observaciones"
                    value={form.observaciones}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        observaciones:
                          event.target.value,
                      }))
                    }
                  />
                </Grid>
              </Grid>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Stack
                direction="row"
                gap={1.25}
                sx={{ alignItems: "center",  mb: 2 }}
              >
                <Box
                  sx={{
                    width: 32,
                    height: 32,
                    borderRadius: "50%",
                    display: "grid",
                    placeItems: "center",
                    bgcolor: "primary.main",
                    color: "primary.contrastText",
                    fontWeight: 800,
                    flexShrink: 0,
                  }}
                >
                  2
                </Box>

                <Box>
                  <Typography variant="h6">
                    Checklist de inspección
                  </Typography>

                  <Typography
                    variant="body2"
                    color="text.secondary"
                  >
                    Registra el estado visual y las observaciones de ingreso.
                  </Typography>
                </Box>
              </Stack>

              <Divider sx={{ mb: 3 }} />

              <Grid
                container
                spacing={2}
              >
                {checklist.map(
                  (item, index) => (
                    <Grid
                      size={{
                        xs: 12,
                        xl: 6,
                      }}
                      key={item.codigo}
                    >
                      <Paper
                        variant="outlined"
                        sx={{
                          p: {
                            xs: 1.75,
                            sm: 2,
                          },
                          height: "100%",
                          borderRadius: 2,
                          transition:
                            "border-color 160ms ease, transform 160ms ease",
                          "&:hover": {
                            borderColor: "primary.main",
                            transform: "translateY(-1px)",
                          },
                        }}
                      >
                        <Typography
                          sx={{
                            fontWeight: 600,
                          }}
                        >
                          {item.nombre}
                        </Typography>

                        <RadioGroup
                          row
                          value={item.estado}
                          sx={{
                            mt: 0.75,
                            mb: 1.25,
                            columnGap: 0.5,
                            rowGap: 0.25,
                            flexWrap: "wrap",
                          }}
                          onChange={(event) =>
                            updateChecklist(
                              index,
                              {
                                estado:
                                  event.target
                                    .value,
                              },
                            )
                          }
                        >
                          <FormControlLabel
                            value="BUENO"
                            control={
                              <Radio size="small" />
                            }
                            label="Bueno"
                          />

                          <FormControlLabel
                            value="OBSERVACION"
                            control={
                              <Radio size="small" />
                            }
                            label="Observación"
                          />

                          <FormControlLabel
                            value="MALO"
                            control={
                              <Radio size="small" />
                            }
                            label="Malo"
                          />

                          <FormControlLabel
                            value="NO_APLICA"
                            control={
                              <Radio size="small" />
                            }
                            label="N/A"
                          />
                        </RadioGroup>

                        <TextField
                          fullWidth
                          size="small"
                          label="Comentario"
                          value={item.comentario}
                          onChange={(event) =>
                            updateChecklist(
                              index,
                              {
                                comentario:
                                  event.target
                                    .value,
                              },
                            )
                          }
                        />
                      </Paper>
                    </Grid>
                  ),
                )}
              </Grid>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Typography
                variant="h6"
                gutterBottom
              >
                3. Accesorios entregados
              </Typography>

              <Divider sx={{ mb: 2 }} />

              <Grid
                container
                spacing={1}
              >
                {accessories.map(
                  (item, index) => (
                    <Grid
                      size={{
                        xs: 12,
                        sm: 6,
                        md: 3,
                      }}
                      key={item.nombre}
                    >
                      <FormControlLabel
                        control={
                          <Checkbox
                            checked={
                              item.entregado
                            }
                            onChange={(
                              event,
                            ) =>
                              updateAccessory(
                                index,
                                {
                                  entregado:
                                    event.target
                                      .checked,
                                },
                              )
                            }
                          />
                        }
                        label={item.nombre}
                      />
                    </Grid>
                  ),
                )}
              </Grid>

              <Divider sx={{ my: 2 }} />

              <FormControlLabel
                control={
                  <Checkbox
                    checked={form.generar_ot}
                    onChange={(event) =>
                      setForm((current) => ({
                        ...current,
                        generar_ot:
                          event.target.checked,
                      }))
                    }
                  />
                }
                label="Generar orden de trabajo automáticamente"
              />
            </CardContent>
          </Card>

          <Stack
            sx={{
              flexDirection: {
                xs: "column",
                sm: "row",
              },
              justifyContent: "flex-end",
              gap: 2,
            }}
          >
            <Button
              variant="outlined"
              onClick={resetForm}
              disabled={saving}
            >
              Limpiar
            </Button>

            <Button
              size="large"
              variant="contained"
              onClick={saveReception}
              disabled={
                saving || loadingCatalogs
              }
              startIcon={
                saving ? (
                  <CircularProgress
                    size={20}
                    color="inherit"
                  />
                ) : (
                  <AssignmentTurnedInIcon />
                )
              }
            >
              {saving
                ? "Guardando..."
                : form.generar_ot
                  ? "Guardar y generar OT"
                  : "Guardar recepción"}
            </Button>
          </Stack>
        </Stack>
      ) : (
        <Card>
          <CardContent>
            <Stack
              sx={{
                flexDirection: "row",
                justifyContent:
                  "space-between",
                alignItems: "center",
                gap: 2,
                mb: 2,
              }}
            >
              <Typography variant="h6">
                Historial de recepciones
              </Typography>

              <Tooltip title="Actualizar">
                <IconButton
                  onClick={loadReceptions}
                  disabled={loadingList}
                >
                  <RefreshIcon />
                </IconButton>
              </Tooltip>
            </Stack>

            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>
                      Número
                    </TableCell>

                    <TableCell>
                      Fecha
                    </TableCell>

                    <TableCell>
                      Cliente
                    </TableCell>

                    <TableCell>
                      Vehículo/Equipo
                    </TableCell>

                    <TableCell>
                      Prioridad
                    </TableCell>

                    <TableCell>
                      Estado
                    </TableCell>

                    <TableCell>
                      OT
                    </TableCell>

                    <TableCell align="right">
                      Detalle
                    </TableCell>
                  </TableRow>
                </TableHead>

                <TableBody>
                  {loadingList && (
                    <TableRow>
                      <TableCell
                        colSpan={8}
                      >
                        <Stack
                          sx={{
                            minHeight: 130,
                            alignItems:
                              "center",
                            justifyContent:
                              "center",
                            gap: 1,
                          }}
                        >
                          <CircularProgress
                            size={28}
                          />

                          <Typography color="text.secondary">
                            Cargando
                            recepciones...
                          </Typography>
                        </Stack>
                      </TableCell>
                    </TableRow>
                  )}

                  {!loadingList &&
                    receptions.length ===
                      0 && (
                      <TableRow>
                        <TableCell
                          colSpan={8}
                        >
                          <Alert severity="info">
                            Aún no existen
                            recepciones.
                          </Alert>
                        </TableCell>
                      </TableRow>
                    )}

                  {!loadingList &&
                    receptions.map((item) => (
                      <TableRow
                        key={item.id}
                        hover
                      >
                        <TableCell>
                          <strong>
                            {safeText(
                              item.numero,
                              "—",
                            )}
                          </strong>
                        </TableCell>

                        <TableCell>
                          {formatDate(
                            item.fecha_recepcion,
                          )}
                        </TableCell>

                        <TableCell>
                          {safeText(
                            item.cliente
                              ?.nombre,
                            "—",
                          )}
                        </TableCell>

                        <TableCell>
                          {vehicleLabel(
                            item.vehiculo,
                          )}
                        </TableCell>

                        <TableCell>
                          <Chip
                            size="small"
                            color={priorityColor(
                              item.prioridad,
                            )}
                            label={priorityLabel(
                              item.prioridad,
                            )}
                          />
                        </TableCell>

                        <TableCell>
                          {statusLabel(
                            item.estado,
                          )}
                        </TableCell>

                        <TableCell>
                          {safeText(
                            item.orden_trabajo
                              ?.numero_ot,
                            "—",
                          )}
                        </TableCell>

                        <TableCell align="right">
                          <IconButton
                            onClick={() =>
                              setDetail(item)
                            }
                          >
                            <VisibilityIcon />
                          </IconButton>
                        </TableCell>
                      </TableRow>
                    ))}
                </TableBody>
              </Table>
            </TableContainer>
          </CardContent>
        </Card>
      )}

      <Dialog
        open={Boolean(result)}
        onClose={() => setResult(null)}
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>
          Recepción creada
        </DialogTitle>

        <DialogContent>
          <Stack
            sx={{
              gap: 2,
              mt: 1,
            }}
          >
            <Alert
              icon={<CheckCircleIcon />}
              severity="success"
            >
              La recepción fue registrada
              correctamente.
            </Alert>

            <Typography
              variant="h4"
              sx={{
                textAlign: "center",
              }}
            >
              {safeText(
                result?.numero,
                "Recepción",
              )}
            </Typography>

            {result?.orden_trabajo && (
              <Paper
                variant="outlined"
                sx={{
                  p: 2,
                  textAlign: "center",
                }}
              >
                <Typography color="text.secondary">
                  Orden de trabajo generada
                </Typography>

                <Typography variant="h5">
                  {safeText(
                    result.orden_trabajo
                      .numero_ot,
                    "OT generada",
                  )}
                </Typography>
              </Paper>
            )}
          </Stack>
        </DialogContent>

        <DialogActions>
          <Button
            onClick={() =>
              setResult(null)
            }
          >
            Cerrar
          </Button>

          <Button
            variant="contained"
            onClick={() => {
              setResult(null);
              setTab("list");
            }}
          >
            Ver historial
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog
        open={Boolean(detail)}
        onClose={() => setDetail(null)}
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          {safeText(
            detail?.numero,
            "Detalle de recepción",
          )}
        </DialogTitle>

        <DialogContent>
          <Grid
            container
            spacing={2}
            sx={{ mt: 0 }}
          >
            <Grid
              size={{
                xs: 12,
                md: 6,
              }}
            >
              <Typography color="text.secondary">
                Cliente
              </Typography>

              <Typography>
                {safeText(
                  detail?.cliente?.nombre,
                  "—",
                )}
              </Typography>
            </Grid>

            <Grid
              size={{
                xs: 12,
                md: 6,
              }}
            >
              <Typography color="text.secondary">
                Vehículo/Equipo
              </Typography>

              <Typography>
                {vehicleLabel(
                  detail?.vehiculo,
                )}
              </Typography>
            </Grid>

            <Grid
              size={{
                xs: 12,
              }}
            >
              <Typography color="text.secondary">
                Motivo
              </Typography>

              <Typography>
                {safeText(
                  detail?.motivo_ingreso,
                  "—",
                )}
              </Typography>
            </Grid>

            <Grid
              size={{
                xs: 12,
                md: 6,
              }}
            >
              <Typography color="text.secondary">
                Estado
              </Typography>

              <Typography>
                {statusLabel(
                  detail?.estado,
                )}
              </Typography>
            </Grid>

            <Grid
              size={{
                xs: 12,
                md: 6,
              }}
            >
              <Typography color="text.secondary">
                OT
              </Typography>

              <Typography>
                {safeText(
                  detail?.orden_trabajo
                    ?.numero_ot,
                  "Sin OT",
                )}
              </Typography>
            </Grid>
          </Grid>
        </DialogContent>

        <DialogActions>
          <Button
            onClick={() =>
              setDetail(null)
            }
          >
            Cerrar
          </Button>
        </DialogActions>
      </Dialog>

      <Snackbar
        open={notice.open}
        autoHideDuration={5000}
        onClose={() =>
          setNotice((current) => ({
            ...current,
            open: false,
          }))
        }
        anchorOrigin={{
          vertical: "bottom",
          horizontal: "left",
        }}
      >
        <Alert
          variant="filled"
          severity={notice.severity}
          onClose={() =>
            setNotice((current) => ({
              ...current,
              open: false,
            }))
          }
        >
          {safeText(
            notice.message,
            "Ocurrió un error.",
          )}
        </Alert>
      </Snackbar>
    </Box>
  );
}
