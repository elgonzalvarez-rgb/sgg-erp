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
  columns,
}) {
  const navigate = useNavigate();
  const visible = (columns || ["cliente","rut","contacto","telefono","correo","estado","acciones"].map(id => ({ id, visible:true }))).filter(c => c.visible !== false);
  const cell = (id, cliente) => ({
    cliente: <><Typography sx={{fontWeight:700}}>{display(cliente.nombre)}</Typography><Typography variant="caption" color="text.secondary">{display(cliente.giro)}</Typography></>,
    rut: display(cliente.rut), contacto: display(cliente.contacto), telefono: display(cliente.telefono), correo: display(cliente.email),
    estado: <Chip size="small" color={cliente.activo===false?"default":"success"} label={cliente.activo===false?"Inactivo":"Activo"}/>,
    acciones: <Stack direction="row" gap={.25} justifyContent="flex-end"><Tooltip title="Ver vehículos"><IconButton onClick={()=>navigate(`/vehiculos?cliente_id=${cliente.id}`)}><VisibilityIcon/></IconButton></Tooltip><Tooltip title="Editar cliente"><IconButton onClick={()=>navigate(`/clientes/editar/${cliente.id}`)}><EditIcon/></IconButton></Tooltip><Tooltip title="Desactivar cliente"><IconButton color="error" onClick={()=>onDelete(cliente.id)}><DeleteIcon/></IconButton></Tooltip></Stack>,
  })[id];
  const labels={cliente:"Cliente",rut:"RUT",contacto:"Contacto",telefono:"Teléfono",correo:"Correo",estado:"Estado",acciones:"Acciones"};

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
            {visible.map(c=><TableCell key={c.id} align={c.id==="acciones"?"right":"left"}>{labels[c.id]}</TableCell>)}
          </TableRow>
        </TableHead>

        <TableBody>
          {loading && (
            <TableRow>
              <TableCell colSpan={visible.length}>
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
                <TableCell colSpan={visible.length}>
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
                {visible.map(c=><TableCell key={c.id} align={c.id==="acciones"?"right":"left"}>{cell(c.id,cliente)}</TableCell>)}
                {/*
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
                    gap={0.25}
                   sx={{ justifyContent: "flex-end", }}>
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
                </TableCell> */}
              </TableRow>
            ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
