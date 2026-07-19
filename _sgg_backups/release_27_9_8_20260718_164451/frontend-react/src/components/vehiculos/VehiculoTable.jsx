import {
  Alert,
  Box,
  Chip,
  CircularProgress,
  IconButton,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Tooltip,
  Typography,
} from "@mui/material";
import DeleteIcon from "@mui/icons-material/Delete";
import EditIcon from "@mui/icons-material/Edit";
import VisibilityIcon from "@mui/icons-material/Visibility";
import { useNavigate } from "react-router-dom";


function formatNumber(value) {
  if (
    value === null ||
    value === undefined
  ) {
    return "—";
  }

  return Number(value).toLocaleString(
    "es-CL",
  );
}


export default function VehiculoTable({
  vehiculos,
  loading,
  onDelete,
}) {
  const navigate = useNavigate();

  return (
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
              Patente/Equipo
            </TableCell>
            <TableCell>
              Vehículo/Equipo
            </TableCell>
            <TableCell>
              Cliente
            </TableCell>
            <TableCell>
              Ubicación
            </TableCell>
            <TableCell>
              Año
            </TableCell>
            <TableCell align="right">
              Kilometraje
            </TableCell>
            <TableCell>
              Estado
            </TableCell>
            <TableCell align="right">
              Acciones
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {loading && (
            <TableRow>
              <TableCell colSpan={8}>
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
                    Cargando vehículos y equipos...
                  </Typography>
                </Stack>
              </TableCell>
            </TableRow>
          )}

          {!loading &&
            vehiculos.length === 0 && (
              <TableRow>
                <TableCell colSpan={8}>
                  <Box sx={{ py: 2 }}>
                    <Alert severity="info">
                      No existen vehículos o equipos que
                      coincidan con los filtros.
                    </Alert>
                  </Box>
                </TableCell>
              </TableRow>
            )}

          {!loading &&
            vehiculos.map(
              (vehiculo) => (
                <TableRow
                  key={vehiculo.id}
                  hover
                >
                  <TableCell>
                    <Chip
                      label={
                        vehiculo.patente ||
                        "SIN PATENTE"
                      }
                      color="primary"
                      variant="outlined"
                    />
                  </TableCell>

                  <TableCell>
                    <Typography
                      sx={{
                        fontWeight: 700,
                      }}
                    >
                      {[
                        vehiculo.marca,
                        vehiculo.modelo,
                      ]
                        .filter(Boolean)
                        .join(" ") || "—"}
                    </Typography>

                    <Typography
                      variant="caption"
                      color="text.secondary"
                    >
                      {vehiculo.tipo ||
                        vehiculo.color ||
                        "Sin detalle"}
                    </Typography>
                  </TableCell>

                  <TableCell>
                    <Typography sx={{ fontWeight: 600 }}>
                      {vehiculo.cliente?.nombre ||
                        vehiculo.cliente_nombre ||
                        vehiculo.propietario ||
                        "—"}
                    </Typography>
                    {vehiculo.cliente?.rut && (
                      <Typography
                        variant="caption"
                        color="text.secondary"
                      >
                        {vehiculo.cliente.rut}
                      </Typography>
                    )}
                  </TableCell>

                  <TableCell>
                    <Typography sx={{ fontWeight: 600 }}>
                      {vehiculo.ubicacion_equipo || "—"}
                    </Typography>
                    {vehiculo.direccion_equipo && (
                      <Typography
                        variant="caption"
                        color="text.secondary"
                      >
                        {vehiculo.direccion_equipo}
                      </Typography>
                    )}
                  </TableCell>

                  <TableCell>
                    {vehiculo.anio || "—"}
                  </TableCell>

                  <TableCell align="right">
                    {formatNumber(
                      vehiculo.kilometraje,
                    )}
                  </TableCell>

                  <TableCell>
                    <Chip
                      size="small"
                      color={
                        vehiculo.activo ===
                        false
                          ? "default"
                          : "success"
                      }
                      label={
                        vehiculo.activo ===
                        false
                          ? "Inactivo"
                          : "Activo"
                      }
                    />
                  </TableCell>

                  <TableCell align="right">
                    <Stack
                      direction="row"
                      gap={0.25}
                     sx={{ justifyContent: "flex-end", }}>
                      <Tooltip title="Ver detalle">
                        <IconButton
                          onClick={() =>
                            navigate(
                              `/vehiculos/${vehiculo.id}`,
                            )
                          }
                        >
                          <VisibilityIcon />
                        </IconButton>
                      </Tooltip>

                      <Tooltip title="Editar vehículo">
                        <IconButton
                          onClick={() =>
                            navigate(
                              `/vehiculos/editar/${vehiculo.id}`,
                            )
                          }
                        >
                          <EditIcon />
                        </IconButton>
                      </Tooltip>

                      <Tooltip title="Desactivar vehículo">
                        <IconButton
                          color="error"
                          onClick={() =>
                            onDelete(
                              vehiculo.id,
                            )
                          }
                        >
                          <DeleteIcon />
                        </IconButton>
                      </Tooltip>
                    </Stack>
                  </TableCell>
                </TableRow>
              ),
            )}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
