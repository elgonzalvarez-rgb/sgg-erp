import {
  Alert,
  Chip,
  LinearProgress,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";

import {
  controlColor,
  money,
} from "./utils";


export default function BudgetControlTable({
  rows,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen presupuestos activos
        para el período seleccionado.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Partida</TableCell>
            <TableCell>Dimensión</TableCell>
            <TableCell align="right">
              Presupuesto
            </TableCell>
            <TableCell align="right">
              Ejecutado
            </TableCell>
            <TableCell align="right">
              Disponible
            </TableCell>
            <TableCell>
              Ejecución
            </TableCell>
            <TableCell>Estado</TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.presupuesto_id}
              hover
            >
              <TableCell>
                <strong>{row.nombre}</strong>
              </TableCell>

              <TableCell>
                {row.proveedor ||
                  row.centro_costo ||
                  row.categoria ||
                  "Presupuesto global"}
              </TableCell>

              <TableCell align="right">
                {money(row.presupuestado)}
              </TableCell>

              <TableCell align="right">
                {money(row.ejecutado)}
              </TableCell>

              <TableCell align="right">
                {money(row.disponible)}
              </TableCell>

              <TableCell sx={{ minWidth: 180 }}>
                <Stack sx={{ gap: 0.5 }}>
                  <Typography variant="caption">
                    {row.porcentaje_ejecucion.toFixed(
                      1,
                    )}
                    %
                  </Typography>

                  <LinearProgress
                    variant="determinate"
                    value={Math.min(
                      row.porcentaje_ejecucion,
                      100,
                    )}
                    color={controlColor(
                      row.estado_control,
                    )}
                  />
                </Stack>
              </TableCell>

              <TableCell>
                <Chip
                  size="small"
                  color={controlColor(
                    row.estado_control,
                  )}
                  label={row.estado_control}
                />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
