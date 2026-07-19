import { useEffect, useState } from "react";
import { Alert, Box, CircularProgress, Typography } from "@mui/material";
import { useNavigate, useParams } from "react-router-dom";

import VehiculoForm from "../../components/vehiculos/VehiculoForm";
import { actualizarVehiculo, obtenerVehiculo } from "../../services/vehiculoApi";

export default function EditarVehiculo() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [vehiculo, setVehiculo] = useState(null);
  const [loadError, setLoadError] = useState("");

  useEffect(() => {
    let active = true;

    async function cargar() {
      try {
        const data = await obtenerVehiculo(id);
        if (active) setVehiculo(data);
      } catch (error) {
        if (active) {
          setLoadError(
            error?.response?.data?.error?.message ||
              error?.response?.data?.detail ||
              "No fue posible cargar el vehículo.",
          );
        }
      }
    }

    cargar();
    return () => {
      active = false;
    };
  }, [id]);

  async function guardar(payload) {
    await actualizarVehiculo(id, payload);
    navigate("/vehiculos", {
      replace: true,
      state: { notice: "Vehículo y propietario actualizados correctamente." },
    });
  }

  if (loadError) return <Alert severity="error">{String(loadError)}</Alert>;
  if (!vehiculo) return <CircularProgress />;

  return (
    <Box sx={{ minWidth: 0, maxWidth: 1100 }}>
      <Typography variant="h4" mb={1}>
        Editar vehículo o equipo
      </Typography>
      <Typography color="text.secondary" mb={3}>
        El cliente seleccionado será el propietario del vehículo o equipo utilizado por Recepción y las órdenes de trabajo.
      </Typography>
      <VehiculoForm
        vehiculo={vehiculo}
        setVehiculo={setVehiculo}
        guardar={guardar}
        submitLabel="Guardar cambios"
      />
    </Box>
  );
}
