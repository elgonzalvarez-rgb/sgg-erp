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
  Chip,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Snackbar,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import VisibilityIcon from "@mui/icons-material/Visibility";
import { useNavigate } from "react-router-dom";

import PageHeader from "../../components/common/PageHeader";
import {
  listarMecanicos,
  listarOrdenesTrabajo,
} from "../../api/workOrdersApi";


const ESTADOS = [
  "Recepción",
  "Diagnóstico",
  "Cotización",
  "Esperando aprobación",
  "En reparación",
  "Esperando repuestos",
  "Pausada",
  "Control de calidad",
  "Terminada",
  "Entregada",
  "Cancelada",
];

const PRIORIDADES = [
  "Normal",
  "Media",
  "Alta",
  "Crítica",
];


function colorEstado(estado) {
  if (
    [
      "Entregada",
      "Terminada",
    ].includes(estado)
  ) {
    return "success";
  }

  if (estado === "Cancelada") {
    return "error";
  }

  if (
    [
      "Esperando repuestos",
      "Esperando aprobación",
      "Pausada",
    ].includes(estado)
  ) {
    return "warning";
  }

  return "info";
}


function mensajeError(
  error,
  fallback,
) {
  return (
    error?.response?.data?.error
      ?.message ||
    error?.response?.data?.detail ||
    fallback
  );
}


export default function OrdenesPage() {
  const navigate = useNavigate();
  const [ordenes, setOrdenes] =
    useState([]);
  const [mecanicos, setMecanicos] =
    useState([]);
  const [loading, setLoading] =
    useState(true);
  const [filters, setFilters] =
    useState({
      q: "",
      status: "",
      priority: "",
      mechanic_id: "",
    });
  const [notice, setNotice] =
    useState({
      open: false,
      severity: "error",
      message: "",
    });

  const params = useMemo(() => {
    const result = {
      limit: 100,
    };

    if (filters.q.trim()) {
      result.q =
        filters.q.trim();
    }

    if (filters.status) {
      result.status =
        filters.status;
    }

    if (filters.priority) {
      result.priority =
        filters.priority;
    }

    if (filters.mechanic_id) {
      result.mechanic_id =
        Number(
          filters.mechanic_id,
        );
    }

    return result;
  }, [filters]);

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [
        ordersData,
        mechanicsData,
      ] = await Promise.all([
        listarOrdenesTrabajo(
          params,
        ),
        listarMecanicos(),
      ]);

      setOrdenes(
        Array.isArray(ordersData)
          ? ordersData
          : [],
      );
      setMecanicos(
        Array.isArray(mechanicsData)
          ? mechanicsData
          : [],
      );
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message: mensajeError(
          error,
          "No fue posible cargar las órdenes de trabajo.",
        ),
      });
    } finally {
      setLoading(false);
    }
  }, [params]);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Operación del taller"
        title="Órdenes de trabajo"
        subtitle={
          "Controla diagnóstico, prioridad, mecánico responsable y avance operativo desde una sola vista."
        }
        actions={
          <Button
            variant="outlined"
            startIcon={
              <RefreshIcon />
            }
            onClick={load}
          >
            Actualizar
          </Button>
        }
      />

      <Card sx={{ mb: 2.5 }}>
        <CardContent>
          <Box
            sx={{
              display: "grid",
              gridTemplateColumns: {
                xs: "1fr",
                md:
                  "minmax(260px, 2fr) repeat(3, minmax(170px, 1fr))",
              },
              gap: 2,
            }}
          >
            <TextField
              label="Buscar orden de trabajo"
              placeholder={
                "Número OT, cliente o patente"
              }
              value={filters.q}
              onChange={(event) =>
                setFilters(
                  (current) => ({
                    ...current,
                    q:
                      event.target.value,
                  }),
                )
              }
            />

            <FormControl>
              <InputLabel>
                Estado de la orden
              </InputLabel>
              <Select
                label="Estado de la orden"
                value={filters.status}
                onChange={(event) =>
                  setFilters(
                    (current) => ({
                      ...current,
                      status:
                        event.target
                          .value,
                    }),
                  )
                }
              >
                <MenuItem value="">
                  Todos los estados
                </MenuItem>
                {ESTADOS.map(
                  (estado) => (
                    <MenuItem
                      key={estado}
                      value={estado}
                    >
                      {estado}
                    </MenuItem>
                  ),
                )}
              </Select>
            </FormControl>

            <FormControl>
              <InputLabel>
                Nivel de prioridad
              </InputLabel>
              <Select
                label="Nivel de prioridad"
                value={
                  filters.priority
                }
                onChange={(event) =>
                  setFilters(
                    (current) => ({
                      ...current,
                      priority:
                        event.target
                          .value,
                    }),
                  )
                }
              >
                <MenuItem value="">
                  Todas las prioridades
                </MenuItem>
                {PRIORIDADES.map(
                  (priority) => (
                    <MenuItem
                      key={priority}
                      value={priority}
                    >
                      {priority}
                    </MenuItem>
                  ),
                )}
              </Select>
            </FormControl>

            <FormControl>
              <InputLabel>
                Mecánico responsable
              </InputLabel>
              <Select
                label="Mecánico responsable"
                value={
                  filters.mechanic_id
                }
                onChange={(event) =>
                  setFilters(
                    (current) => ({
                      ...current,
                      mechanic_id:
                        event.target
                          .value,
                    }),
                  )
                }
              >
                <MenuItem value="">
                  Todos los mecánicos
                </MenuItem>
                {mecanicos.map(
                  (mecanico) => (
                    <MenuItem
                      key={mecanico.id}
                      value={
                        mecanico.id
                      }
                    >
                      {mecanico.nombre}
                    </MenuItem>
                  ),
                )}
              </Select>
            </FormControl>
          </Box>

          <Typography
            variant="body2"
            color="text.secondary"
            sx={{ mt: 2 }}
          >
            {ordenes.length} orden(es)
            encontrada(s)
          </Typography>
        </CardContent>
      </Card>

      <TableContainer
        sx={{
          border: 1,
          borderColor: "divider",
          borderRadius: 2,
          bgcolor: "background.paper",
          overflowX: "auto",
        }}
      >
        <Table sx={{ minWidth: 1120 }}>
          <TableHead>
            <TableRow>
              <TableCell>
                Orden
              </TableCell>
              <TableCell>
                Cliente
              </TableCell>
              <TableCell>
                Vehículo
              </TableCell>
              <TableCell>
                Estado
              </TableCell>
              <TableCell>
                Prioridad
              </TableCell>
              <TableCell>
                Mecánico
              </TableCell>
              <TableCell>
                Fecha de ingreso
              </TableCell>
              <TableCell align="right">
                Modalidad / Total
              </TableCell>
              <TableCell align="right">
                Acción
              </TableCell>
            </TableRow>
          </TableHead>

          <TableBody>
            {loading && (
              <TableRow>
                <TableCell colSpan={9}>
                  <Stack
                    sx={{
                      minHeight: 180,
                      alignItems: "center",
                      justifyContent:
                        "center",
                      gap: 1.25,
                    }}
                  >
                    <CircularProgress
                      size={30}
                    />
                    <Typography
                      color="text.secondary"
                    >
                      Cargando órdenes...
                    </Typography>
                  </Stack>
                </TableCell>
              </TableRow>
            )}

            {!loading &&
              ordenes.length === 0 && (
                <TableRow>
                  <TableCell colSpan={9}>
                    <Box sx={{ py: 2 }}>
                      <Alert severity="info">
                        No existen órdenes
                        para los filtros
                        seleccionados.
                      </Alert>
                    </Box>
                  </TableCell>
                </TableRow>
              )}

            {!loading &&
              ordenes.map((ot) => (
                <TableRow
                  key={ot.id}
                  hover
                >
                  <TableCell>
                    <Typography
                      sx={{
                        fontWeight: 800,
                      }}
                    >
                      {ot.numero_ot}
                    </Typography>
                  </TableCell>

                  <TableCell>
                    {ot.cliente?.nombre ||
                      "—"}
                  </TableCell>

                  <TableCell>
                    {ot.vehiculo
                      ? `${ot.vehiculo.patente} · ${ot.vehiculo.marca} ${ot.vehiculo.modelo}`
                      : "—"}
                  </TableCell>

                  <TableCell>
                    <Chip
                      size="small"
                      color={colorEstado(
                        ot.estado,
                      )}
                      label={ot.estado}
                    />
                  </TableCell>

                  <TableCell>
                    {ot.prioridad}
                  </TableCell>

                  <TableCell>
                    {ot.mecanico?.nombre ||
                      "Sin asignar"}
                  </TableCell>

                  <TableCell>
                    {ot.fecha_ingreso
                      ? new Date(
                          ot.fecha_ingreso,
                        ).toLocaleString(
                          "es-CL",
                        )
                      : "—"}
                  </TableCell>

                  <TableCell align="right">
                    {ot.modalidad_operacion === "MANTENIMIENTO_ACTIVO_PROPIO" ? (
                      <Chip size="small" color="success" label="Activo propio" />
                    ) : Number(ot.total || 0).toLocaleString("es-CL", {
                      style: "currency",
                      currency: "CLP",
                      maximumFractionDigits: 0,
                    })}
                  </TableCell>

                  <TableCell align="right">
                    <Button
                      size="small"
                      startIcon={
                        <VisibilityIcon />
                      }
                      onClick={() =>
                        navigate(
                          `/ot/${ot.id}`,
                        )
                      }
                    >
                      Abrir
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Snackbar
        open={notice.open}
        autoHideDuration={5000}
        onClose={() =>
          setNotice(
            (current) => ({
              ...current,
              open: false,
            }),
          )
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
