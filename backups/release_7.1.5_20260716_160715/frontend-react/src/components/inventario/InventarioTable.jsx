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
import SwapVertIcon from "@mui/icons-material/SwapVert";
import { useNavigate } from "react-router-dom";

import {
  eliminarRepuesto,
} from "../../services/inventarioApi";


function money(value) {
  return Number(value || 0).toLocaleString(
    "es-CL",
    {
      style: "currency",
      currency: "CLP",
      maximumFractionDigits: 0,
    },
  );
}


export default function InventarioTable({
  repuestos,
  loading,
  actualizar,
  onMovement,
}) {
  const navigate = useNavigate();

  async function remove(id) {
    if (
      !window.confirm(
        "¿Desactivar este repuesto?",
      )
    ) {
      return;
    }

    await eliminarRepuesto(id);
    await actualizar();
  }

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
      <Table sx={{ minWidth: 1020 }}>
        <TableHead>
          <TableRow>
            <TableCell>
              Código
            </TableCell>
            <TableCell>
              Repuesto
            </TableCell>
            <TableCell>
              Ubicación
            </TableCell>
            <TableCell align="right">
              Stock
            </TableCell>
            <TableCell align="right">
              Mínimo
            </TableCell>
            <TableCell align="right">
              Precio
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
                    Cargando inventario...
                  </Typography>
                </Stack>
              </TableCell>
            </TableRow>
          )}

          {!loading &&
            repuestos.length === 0 && (
              <TableRow>
                <TableCell colSpan={8}>
                  <Box sx={{ py: 2 }}>
                    <Alert severity="info">
                      No existen repuestos para
                      la búsqueda seleccionada.
                    </Alert>
                  </Box>
                </TableCell>
              </TableRow>
            )}

          {!loading &&
            repuestos.map((repuesto) => (
              <TableRow
                key={repuesto.id}
                hover
              >
                <TableCell>
                  <Typography
                    sx={{
                      fontWeight: 700,
                    }}
                  >
                    {repuesto.codigo}
                  </Typography>
                </TableCell>

                <TableCell>
                  <Typography
                    sx={{
                      fontWeight: 650,
                    }}
                  >
                    {repuesto.nombre}
                  </Typography>

                  <Typography
                    variant="caption"
                    color="text.secondary"
                  >
                    {repuesto.categoria ||
                      repuesto.unidad ||
                      "Sin categoría"}
                  </Typography>
                </TableCell>

                <TableCell>
                  {repuesto.ubicacion ||
                    "—"}
                </TableCell>

                <TableCell align="right">
                  {Number(
                    repuesto.stock || 0,
                  ).toLocaleString(
                    "es-CL",
                  )}{" "}
                  {repuesto.unidad || "UN"}
                </TableCell>

                <TableCell align="right">
                  {Number(
                    repuesto.stock_minimo ||
                      0,
                  ).toLocaleString(
                    "es-CL",
                  )}
                </TableCell>

                <TableCell align="right">
                  {money(repuesto.precio)}
                </TableCell>

                <TableCell>
                  <Chip
                    size="small"
                    color={
                      repuesto.stock_critico
                        ? "error"
                        : "success"
                    }
                    label={
                      repuesto.stock_critico
                        ? "Stock crítico"
                        : "Disponible"
                    }
                  />
                </TableCell>

                <TableCell align="right">
                  <Stack
                    direction="row"
                    justifyContent="flex-end"
                    gap={0.25}
                  >
                    <Tooltip title="Registrar movimiento">
                      <IconButton
                        color="primary"
                        onClick={() =>
                          onMovement(
                            repuesto,
                          )
                        }
                      >
                        <SwapVertIcon />
                      </IconButton>
                    </Tooltip>

                    <Tooltip title="Editar repuesto">
                      <IconButton
                        onClick={() =>
                          navigate(
                            `/inventario/editar/${repuesto.id}`,
                          )
                        }
                      >
                        <EditIcon />
                      </IconButton>
                    </Tooltip>

                    <Tooltip title="Desactivar repuesto">
                      <IconButton
                        color="error"
                        onClick={() =>
                          remove(
                            repuesto.id,
                          )
                        }
                      >
                        <DeleteIcon />
                      </IconButton>
                    </Tooltip>
                  </Stack>
                </TableCell>
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
