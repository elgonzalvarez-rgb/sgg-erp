import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  Snackbar,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import { useNavigate } from "react-router-dom";

import PageHeader from "../../components/common/PageHeader";
import FiltroVehiculos from "../../components/vehiculos/FiltroVehiculos";
import VehiculoTable from "../../components/vehiculos/VehiculoTable";
import {
  eliminarVehiculo,
  obtenerVehiculos,
} from "../../services/vehiculoApi";


function apiMessage(error, fallback) {
  return (
    error?.response?.data?.error
      ?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    fallback
  );
}


export default function VehiculosPage() {
  const navigate = useNavigate();
  const [vehiculos, setVehiculos] =
    useState([]);
  const [filters, setFilters] =
    useState({
      patente: "",
      cliente: "",
    });
  const [loading, setLoading] =
    useState(true);
  const [notice, setNotice] =
    useState({
      open: false,
      severity: "error",
      message: "",
    });

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const data =
        await obtenerVehiculos();

      setVehiculos(
        Array.isArray(data)
          ? data
          : [],
      );
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message: apiMessage(
          error,
          "No fue posible cargar los vehículos y equipos.",
        ),
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    const patente =
      filters.patente
        .trim()
        .toLowerCase();
    const cliente =
      filters.cliente
        .trim()
        .toLowerCase();

    return vehiculos.filter(
      (vehiculo) => {
        const matchPatente =
          !patente ||
          String(
            vehiculo.patente || "",
          )
            .toLowerCase()
            .includes(patente);

        const clientText = [
          vehiculo.cliente?.nombre,
          vehiculo.cliente_nombre,
          vehiculo.propietario,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase();

        const matchCliente =
          !cliente ||
          clientText.includes(cliente);

        return (
          matchPatente &&
          matchCliente
        );
      },
    );
  }, [filters, vehiculos]);

  async function removeVehicle(id) {
    if (
      !window.confirm(
        "¿Desactivar este vehículo?",
      )
    ) {
      return;
    }

    try {
      await eliminarVehiculo(id);

      setNotice({
        open: true,
        severity: "success",
        message:
          "Vehículo desactivado correctamente.",
      });

      await load();
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message: apiMessage(
          error,
          "No fue posible desactivar el vehículo.",
        ),
      });
    }
  }

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Activos del taller"
        title="Vehículos y Equipos"
        subtitle={
          "Consulta patentes, códigos de equipo, propietarios y datos técnicos con filtros visibles y acciones rápidas."
        }
        actions={
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() =>
              navigate(
                "/vehiculos/nuevo",
              )
            }
          >
            Nuevo vehículo o equipo
          </Button>
        }
      />

      <FiltroVehiculos
        filters={filters}
        onChange={setFilters}
        total={vehiculos.length}
        visible={filtered.length}
      />

      <VehiculoTable
        vehiculos={filtered}
        loading={loading}
        onDelete={removeVehicle}
      />

      <Snackbar
        open={notice.open}
        autoHideDuration={5000}
        onClose={() =>
          setNotice((current) => ({
            ...current,
            open: false,
          }))
        }
      >
        <Alert
          severity={notice.severity}
          variant="filled"
        >
          {String(notice.message)}
        </Alert>
      </Snackbar>
    </Box>
  );
}
