import {
  Alert,
  Box,
  Button,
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


function display(value) {
  return value || "—";
}


export default function ClientesTable({
  clientes,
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
      <Table sx={{ minWidth: 920 }}>
        <TableHead>
          <TableRow>
            <TableCell>
              Cliente
            </TableCell>
            <TableCell>
              RUT
            </TableCell>
            <TableCell>
              Contacto
            </TableCell>
            <TableCell>
              Teléfono
            </TableCell>
            <TableCell>
              Correo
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
              <TableCell colSpan={7}>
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
                    Cargando clientes...
                  </Typography>
                </Stack>
              </TableCell>
            </TableRow>
          )}

          {!loading &&
            clientes.length === 0 && (
              <TableRow>
                <TableCell colSpan={7}>
                  <Box sx={{ py: 2 }}>
                    <Alert severity="info">
                      No existen clientes que
                      coincidan con la búsqueda.
                    </Alert>
                  </Box>
                </TableCell>
              </TableRow>
            )}

          {!loading &&
            clientes.map((cliente) => (
              <TableRow
                key={cliente.id}
                hover
              >
                <TableCell>
                  <Typography
                    sx={{
                      fontWeight: 700,
                    }}
                  >
                    {display(
                      cliente.nombre,
                    )}
                  </Typography>

                  <Typography
                    variant="caption"
                    color="text.secondary"
                  >
                    {display(
                      cliente.giro,
                    )}
                  </Typography>
                </TableCell>

                <TableCell>
                  {display(cliente.rut)}
                </TableCell>

                <TableCell>
                  {display(
                    cliente.contacto,
                  )}
                </TableCell>

                <TableCell>
                  {display(
                    cliente.telefono,
                  )}
                </TableCell>

                <TableCell>
                  {display(
                    cliente.email,
                  )}
                </TableCell>

                <TableCell>
                  <Chip
                    size="small"
                    color={
                      cliente.activo ===
                      false
                        ? "default"
                        : "success"
                    }
                    label={
                      cliente.activo ===
                      false
                        ? "Inactivo"
                        : "Activo"
                    }
                  />
                </TableCell>

                <TableCell align="right">
                  <Stack
                    direction="row"
                    justifyContent="flex-end"
                    gap={0.25}
                  >
                    <Tooltip title="Ver vehículos">
                      <IconButton
                        onClick={() =>
                          navigate(
                            `/vehiculos?cliente_id=${cliente.id}`,
                          )
                        }
                      >
                        <VisibilityIcon />
                      </IconButton>
                    </Tooltip>

                    <Tooltip title="Editar cliente">
                      <IconButton
                        onClick={() =>
                          navigate(
                            `/clientes/editar/${cliente.id}`,
                          )
                        }
                      >
                        <EditIcon />
                      </IconButton>
                    </Tooltip>

                    <Tooltip title="Desactivar cliente">
                      <IconButton
                        color="error"
                        onClick={() =>
                          onDelete(
                            cliente.id,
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
