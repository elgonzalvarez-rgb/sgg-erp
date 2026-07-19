import { useState } from "react";
import { Box, Typography } from "@mui/material";
import { useNavigate } from "react-router-dom";

import VehiculoForm from "../../components/vehiculos/VehiculoForm";
import { crearVehiculo } from "../../services/vehiculoApi";

const INITIAL_VEHICLE = {
  cliente_id: "",
  patente: "",
  vin: "",
  marca: "",
  modelo: "",
  anio: "",
  tipo_vehiculo: "",
  combustible: "",
  kilometraje: 0,
  color: "",
  motor: "",
  observaciones: "",
  ubicacion_equipo: "",
  direccion_equipo: "",
  contacto_responsable: "",
  fecha_instalacion: "",
  fecha_ultima_visita: "",
  frecuencia_meses: 6,
  proxima_visita: null,
  activo: true,
};

export default function NuevoVehiculo() {
  const navigate = useNavigate();
  const [vehiculo, setVehiculo] = useState(INITIAL_VEHICLE);

  async function guardar(payload) {
    await crearVehiculo(payload);
    navigate("/vehiculos", {
      replace: true,
      state: { notice: "Vehículo registrado y asignado correctamente." },
    });
  }

  return (
    <Box sx={{ minWidth: 0, maxWidth: 1100 }}>
      <Typography variant="h4" mb={1}>
        Nuevo vehículo o equipo
      </Typography>
      <Typography color="text.secondary" mb={3}>
        Asigna primero el cliente propietario para mantener la trazabilidad del vehículo o equipo en recepción y órdenes de trabajo.
      </Typography>
      <VehiculoForm
        vehiculo={vehiculo}
        setVehiculo={setVehiculo}
        guardar={guardar}
        submitLabel="Guardar vehículo o equipo"
      />
    </Box>
  );
}
