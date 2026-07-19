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
  Card,
  CardContent,
  InputAdornment,
  Snackbar,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import SearchIcon from "@mui/icons-material/Search";
import { Link } from "react-router-dom";

import PageHeader from "../../components/common/PageHeader";
import TablePreferencesButton from "../../components/common/TablePreferencesButton";
import ClientesTable from "./ClientesTable";
import {
  eliminarCliente,
  obtenerClientes,
} from "../../services/clienteApi";


function apiMessage(error, fallback) {
  const detail =
    error?.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  return (
    error?.response?.data?.error
      ?.message ||
    error?.message ||
    fallback
  );
}


export default function ClientesPage() {
  const defaultColumns=[{id:"cliente",label:"Cliente",required:true},{id:"rut",label:"RUT"},{id:"contacto",label:"Contacto"},{id:"telefono",label:"Teléfono"},{id:"correo",label:"Correo"},{id:"estado",label:"Estado"},{id:"acciones",label:"Acciones",required:true}];
  const [tableColumns,setTableColumns]=useState(defaultColumns);
  const [clientes, setClientes] =
    useState([]);
  const [query, setQuery] =
    useState("");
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
        await obtenerClientes();

      setClientes(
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
          "No fue posible cargar los clientes.",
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
    const normalized =
      query.trim().toLowerCase();

    if (!normalized) {
      return clientes;
    }

    return clientes.filter(
      (cliente) =>
        [
          cliente.nombre,
          cliente.rut,
          cliente.telefono,
          cliente.email,
          cliente.comuna,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase()
          .includes(normalized),
    );
  }, [clientes, query]);

  async function removeClient(id) {
    if (
      !window.confirm(
        "¿Desactivar este cliente?",
      )
    ) {
      return;
    }

    try {
      await eliminarCliente(id);

      setNotice({
        open: true,
        severity: "success",
        message:
          "Cliente desactivado correctamente.",
      });

      await load();
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message: apiMessage(
          error,
          "No fue posible desactivar el cliente.",
        ),
      });
    }
  }

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Datos maestros"
        title="Clientes"
        subtitle={
          "Administra empresas, contactos y condiciones comerciales desde una vista clara y centralizada."
        }
        actions={
          <Stack direction={{xs:"column",sm:"row"}} gap={1}><TablePreferencesButton storageKey="sgg_table_clientes_v1" columns={defaultColumns} onChange={setTableColumns}/><Button
            component={Link}
            to="/clientes/nuevo"
            variant="contained"
            startIcon={<AddIcon />}
          >
            Nuevo cliente
          </Button></Stack>
        }
      />

      <Card sx={{ mb: 2.5 }}>
        <CardContent>
          <Stack
            direction={{
              xs: "column",
              md: "row",
            }}
            gap={2}
           sx={{ justifyContent: "space-between", alignItems: {
              xs: "stretch",
              md: "center",
            }, }}>
            <Box>
              <Typography
                variant="h6"
              >
                Directorio de clientes
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{ mt: 0.35 }}
              >
                {filtered.length} de{" "}
                {clientes.length} registro(s)
                visibles
              </Typography>
            </Box>

            <TextField
              value={query}
              onChange={(event) =>
                setQuery(
                  event.target.value,
                )
              }
              label="Buscar cliente"
              placeholder={
                "Nombre, RUT, teléfono, correo o comuna"
              }
              sx={{
                width: {
                  xs: "100%",
                  md: 420,
                },
              }}
              slotProps={{
                input: {
                  startAdornment: (
                    <InputAdornment position="start">
                      <SearchIcon
                        fontSize="small"
                      />
                    </InputAdornment>
                  ),
                },
              }}
            />
          </Stack>
        </CardContent>
      </Card>

      <ClientesTable
        clientes={filtered}
        loading={loading}
        onDelete={removeClient}
        columns={tableColumns}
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
          {notice.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
