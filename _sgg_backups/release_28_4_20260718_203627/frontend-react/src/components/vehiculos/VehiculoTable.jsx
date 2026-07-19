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
  columns,
}) {
  const navigate = useNavigate();
  const visible=(columns||["codigo","equipo","cliente","ubicacion","anio","kilometraje","estado","acciones"].map(id=>({id,visible:true}))).filter(c=>c.visible!==false);
  const labels={codigo:"Patente/Equipo",equipo:"Vehículo/Equipo",cliente:"Cliente",ubicacion:"Ubicación",anio:"Año",kilometraje:"Kilometraje",estado:"Estado",acciones:"Acciones"};
  const cell=(id,v)=>({
    codigo:<Chip label={v.patente||"SIN PATENTE"} color="primary" variant="outlined"/>,
    equipo:<><Typography sx={{fontWeight:700}}>{[v.marca,v.modelo].filter(Boolean).join(" ")||"—"}</Typography><Typography variant="caption" color="text.secondary">{v.tipo||v.color||"Sin detalle"}</Typography></>,
    cliente:<><Typography sx={{fontWeight:600}}>{v.cliente?.nombre||v.cliente_nombre||v.propietario||"—"}</Typography>{v.cliente?.rut&&<Typography variant="caption" color="text.secondary">{v.cliente.rut}</Typography>}</>,
    ubicacion:<><Typography sx={{fontWeight:600}}>{v.ubicacion_equipo||"—"}</Typography>{v.direccion_equipo&&<Typography variant="caption" color="text.secondary">{v.direccion_equipo}</Typography>}</>,
    anio:v.anio||"—",kilometraje:formatNumber(v.kilometraje),estado:<Chip size="small" color={v.activo===false?"default":"success"} label={v.activo===false?"Inactivo":"Activo"}/>,
    acciones:<Stack direction="row" gap={.25} justifyContent="flex-end"><Tooltip title="Ver detalle"><IconButton onClick={()=>navigate(`/vehiculos/${v.id}`)}><VisibilityIcon/></IconButton></Tooltip><Tooltip title="Editar vehículo"><IconButton onClick={()=>navigate(`/vehiculos/editar/${v.id}`)}><EditIcon/></IconButton></Tooltip><Tooltip title="Desactivar vehículo"><IconButton color="error" onClick={()=>onDelete(v.id)}><DeleteIcon/></IconButton></Tooltip></Stack>,
  })[id];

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
            {visible.map(c=><TableCell key={c.id} align={["kilometraje","acciones"].includes(c.id)?"right":"left"}>{labels[c.id]}</TableCell>)}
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
                    Cargando vehículos y equipos...
                  </Typography>
                </Stack>
              </TableCell>
            </TableRow>
          )}

          {!loading &&
            vehiculos.length === 0 && (
              <TableRow>
                <TableCell colSpan={visible.length}>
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
                  {visible.map(c=><TableCell key={c.id} align={["kilometraje","acciones"].includes(c.id)?"right":"left"}>{cell(c.id,vehiculo)}</TableCell>)}
                  {/* <TableCell>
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
                  </TableCell> */}
                </TableRow>
              ),
            )}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
