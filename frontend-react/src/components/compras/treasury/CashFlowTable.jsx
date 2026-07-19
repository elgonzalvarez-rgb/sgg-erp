import {
  Alert,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from "@mui/material";

import {
  money,
  shortDate,
} from "./utils";


export default function CashFlowTable({
  rows,
}) {
  if (!rows.length) {
    return (
      <Alert severity="success">
        No hay salidas proyectadas
        para el período.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Fecha</TableCell>
            <TableCell align="right">
              Sin programar
            </TableCell>
            <TableCell align="right">
              Pendiente aprobación
            </TableCell>
            <TableCell align="right">
              Aprobado
            </TableCell>
            <TableCell align="right">
              Ejecutado
            </TableCell>
            <TableCell align="right">
              Salida proyectada
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.fecha}
              hover
            >
              <TableCell>
                <Chip
                  size="small"
                  label={shortDate(row.fecha)}
                />
              </TableCell>

              <TableCell align="right">
                {money(
                  row.pendiente_facturas,
                )}
              </TableCell>

              <TableCell align="right">
                {money(
                  row.pagos_programados,
                )}
              </TableCell>

              <TableCell align="right">
                {money(
                  row.pagos_aprobados,
                )}
              </TableCell>

              <TableCell align="right">
                {money(
                  row.pagos_ejecutados,
                )}
              </TableCell>

              <TableCell align="right">
                <strong>
                  {money(
                    row.salida_proyectada,
                  )}
                </strong>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
