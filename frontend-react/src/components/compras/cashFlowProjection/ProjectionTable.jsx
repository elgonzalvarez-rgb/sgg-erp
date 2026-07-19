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


export default function ProjectionTable({
  rows,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen datos proyectados.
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
              Ingresos
            </TableCell>
            <TableCell align="right">
              Egresos
            </TableCell>
            <TableCell align="right">
              Flujo neto
            </TableCell>
            <TableCell align="right">
              Saldo
            </TableCell>
            <TableCell>Estado</TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.fecha}
              hover
            >
              <TableCell>
                {shortDate(row.fecha)}
              </TableCell>

              <TableCell align="right">
                {money(row.ingresos)}
              </TableCell>

              <TableCell align="right">
                {money(row.egresos)}
              </TableCell>

              <TableCell align="right">
                {money(row.flujo_neto)}
              </TableCell>

              <TableCell align="right">
                <strong>
                  {money(
                    row.saldo_proyectado,
                  )}
                </strong>
              </TableCell>

              <TableCell>
                <Chip
                  size="small"
                  color={
                    row.deficit
                      ? "error"
                      : "success"
                  }
                  label={
                    row.deficit
                      ? "DÉFICIT"
                      : "POSITIVO"
                  }
                />
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
