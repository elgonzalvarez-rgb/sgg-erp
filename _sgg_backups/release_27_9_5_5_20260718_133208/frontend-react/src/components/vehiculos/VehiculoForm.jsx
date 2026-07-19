import { useEffect, useMemo, useState } from "react";
import {
  Alert,
  Autocomplete,
  Button,
  Grid,
  MenuItem,
  Stack,
  TextField,
} from "@mui/material";

import { obtenerClientes } from "../../services/clienteApi";

function apiMessage(error) {
  const detail = error?.response?.data?.detail;

  if (Array.isArray(detail)) {
    return detail.map((item) => item?.msg).filter(Boolean).join(" ");
  }

  return (
    error?.response?.data?.error?.message ||
    detail ||
    error?.message ||
    "No fue posible guardar el vehículo."
  );
}

function clientLabel(client) {
  if (!client) return "";
  return [client.rut, client.nombre].filter(Boolean).join(" · ");
}

export default function VehiculoForm({
  vehiculo,
  setVehiculo,
  guardar,
  submitLabel = "Guardar vehículo",
}) {
  const [clientes, setClientes] = useState([]);
  const [loadingClients, setLoadingClients] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const assetType = vehiculo.tipo_vehiculo || "";
  const isHydraulic = assetType === "CENTRAL_HIDRAULICA";

  useEffect(() => {
    let active = true;

    async function cargarClientes() {
      try {
        const data = await obtenerClientes();
        if (active) {
          setClientes(
            (Array.isArray(data) ? data : []).filter(
              (cliente) => cliente.activo !== false,
            ),
          );
        }
      } catch (loadError) {
        if (active) setError(apiMessage(loadError));
      } finally {
        if (active) setLoadingClients(false);
      }
    }

    cargarClientes();
    return () => {
      active = false;
    };
  }, []);

  const selectedClient = useMemo(
    () =>
      clientes.find(
        (cliente) => Number(cliente.id) === Number(vehiculo.cliente_id),
      ) || null,
    [clientes, vehiculo.cliente_id],
  );

  function cambiar(event) {
    const { name, value } = event.target;
    setError("");
    setVehiculo((current) => ({
      ...current,
      [name]: name === "patente" ? value.replace(/[^a-zA-Z0-9]/g, "").toUpperCase() : value,
    }));
  }

  async function enviar(event) {
    event.preventDefault();
    setError("");

    if (!vehiculo.cliente_id) {
      setError("Selecciona el cliente propietario del vehículo o equipo.");
      return;
    }

    if (!assetType) {
      setError("Selecciona el tipo de vehículo o equipo que deseas crear.");
      return;
    }

    if (!String(vehiculo.patente || "").trim()) {
      setError(isHydraulic ? "Ingresa el código de la central hidráulica." : "Ingresa la Patente/Equipo.");
      return;
    }

    if (!/^[A-Za-z0-9]+$/.test(String(vehiculo.patente))) {
      setError("Patente/Equipo solo puede contener letras y números, sin espacios ni símbolos.");
      return;
    }

    if (!String(vehiculo.marca || "").trim()) {
      setError(isHydraulic ? "Ingresa el fabricante de la central hidráulica." : "Ingresa la marca del vehículo o camión.");
      return;
    }

    if (!String(vehiculo.modelo || "").trim()) {
      setError("Ingresa el modelo del vehículo.");
      return;
    }

    setSaving(true);
    try {
      const optionalText = (value) => {
        const normalized = String(value ?? "").trim();
        return normalized || null;
      };

      await guardar({
        ...vehiculo,
        cliente_id: Number(vehiculo.cliente_id),
        patente: String(vehiculo.patente).replace(/[-\s]/g, "").toUpperCase(),
        vin: optionalText(vehiculo.vin),
        tipo_vehiculo: optionalText(vehiculo.tipo_vehiculo),
        combustible: optionalText(vehiculo.combustible),
        color: optionalText(vehiculo.color),
        motor: optionalText(vehiculo.motor),
        observaciones: optionalText(vehiculo.observaciones),
        ubicacion_equipo: optionalText(vehiculo.ubicacion_equipo),
        direccion_equipo: optionalText(vehiculo.direccion_equipo),
        contacto_responsable: optionalText(vehiculo.contacto_responsable),
        fecha_instalacion: vehiculo.fecha_instalacion || null,
        fecha_ultima_visita: vehiculo.fecha_ultima_visita || null,
        frecuencia_meses: isHydraulic ? 6 : Number(vehiculo.frecuencia_meses || 6),
        anio: vehiculo.anio === "" ? null : Number(vehiculo.anio),
        kilometraje: Number(vehiculo.kilometraje || 0),
      });
    } catch (saveError) {
      setError(apiMessage(saveError));
    } finally {
      setSaving(false);
    }
  }

  const fields = isHydraulic
    ? [
        ["patente", "Código del equipo", true],
        ["vin", "N° Equipo o Serie", false],
        ["marca", "Fabricante/Marca", true],
        ["modelo", "Modelo", true],
        ["anio", "Año de fabricación", false, "number"],
        ["combustible", "Fuente de energía", false],
        ["motor", "Motor/Bomba", false],
        ["ubicacion_equipo", "Ubicación o sucursal", true],
        ["direccion_equipo", "Dirección del equipo", false],
        ["contacto_responsable", "Contacto responsable", false],
        ["fecha_instalacion", "Fecha de instalación", false, "date"],
        ["fecha_ultima_visita", "Fecha de última visita", false, "date"],
      ]
    : [
        ["patente", "Patente/Equipo", true],
        ["vin", "VIN o N° Equipo", false],
        ["marca", "Marca", true],
        ["modelo", "Modelo", true],
        ["anio", "Año", false, "number"],
        ["combustible", "Combustible", false],
        ["kilometraje", "Kilometraje", false, "number"],
        ["color", "Color", false],
        ["motor", "Número de motor", false],
      ];

  return (
    <Stack component="form" onSubmit={enviar} spacing={2.5} noValidate>
      {error && <Alert severity="error">{String(error)}</Alert>}

      <Autocomplete
        options={clientes}
        value={selectedClient}
        loading={loadingClients}
        getOptionLabel={clientLabel}
        isOptionEqualToValue={(option, value) => option?.id === value?.id}
        onChange={(_, value) => {
          setError("");
          setVehiculo((current) => ({
            ...current,
            cliente_id: value?.id || "",
          }));
        }}
        renderInput={(params) => (
          <TextField
            {...params}
            required
            fullWidth
            label="Cliente propietario"
            placeholder="Buscar por nombre o RUT"
            helperText="Todo vehículo o equipo debe quedar asignado a un cliente."
          />
        )}
      />

      <TextField
        select
        required
        fullWidth
        name="tipo_vehiculo"
        label="Tipo de vehículo o equipo"
        value={assetType}
        onChange={(event) => {
          const nextType = event.target.value;
          setError("");
          setVehiculo((current) => ({
            ...current,
            tipo_vehiculo: nextType,
            patente: "",
            vin: "",
            marca: "",
            modelo: "",
            anio: "",
            combustible: "",
            kilometraje: 0,
            color: "",
            motor: "",
            ubicacion_equipo: "",
            direccion_equipo: "",
            contacto_responsable: "",
            fecha_instalacion: "",
            fecha_ultima_visita: "",
            frecuencia_meses: 6,
          }));
        }}
        helperText="El formulario cambiará según el activo seleccionado."
      >
        <MenuItem value="VEHICULO_CAMION">Vehículo o Camión</MenuItem>
        <MenuItem value="CENTRAL_HIDRAULICA">Central Hidráulica</MenuItem>
      </TextField>

      {!assetType && (
        <Alert severity="info">
          Selecciona Vehículo o Camión, o Central Hidráulica, para completar sus datos técnicos.
        </Alert>
      )}

      {assetType && <Grid container spacing={2}>
        {fields.map(([name, label, required, type = "text"]) => (
          <Grid key={name} size={{ xs: 12, md: 6 }}>
            <TextField
              required={required}
              fullWidth
              type={type}
              name={name}
              label={label}
              value={vehiculo[name] ?? ""}
              onChange={cambiar}
              inputProps={
                name === "patente"
                  ? { pattern: "[A-Za-z0-9]+", maxLength: 15, autoCapitalize: "characters" }
                  : name === "anio"
                  ? { min: 1900, max: 2100 }
                  : name === "kilometraje"
                    ? { min: 0 }
                    : undefined
              }
            />
          </Grid>
        ))}

        <Grid size={{ xs: 12 }}>
          <TextField
            fullWidth
            multiline
            minRows={3}
            name="observaciones"
            label="Observaciones"
            value={vehiculo.observaciones ?? ""}
            onChange={cambiar}
          />
        </Grid>
      </Grid>}

      <Button
        type="submit"
        variant="contained"
        disabled={saving || loadingClients || !assetType}
        sx={{ alignSelf: { xs: "stretch", sm: "flex-start" }, minHeight: 44 }}
      >
        {saving ? "Guardando..." : submitLabel}
      </Button>
    </Stack>
  );
}
