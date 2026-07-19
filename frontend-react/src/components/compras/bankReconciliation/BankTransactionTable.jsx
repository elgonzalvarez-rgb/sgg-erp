import {
  Alert,
  Button,
  Chip,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from "@mui/material";

import {
  formatDate,
  money,
  stateColor,
} from "./utils";


export default function BankTransactionTable({
  rows,
  onCandidates,
  onUnmatch,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen movimientos bancarios.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Fecha</TableCell>
            <TableCell>Banco / Cuenta</TableCell>
            <TableCell>Descripción</TableCell>
            <TableCell>Estado</TableCell>
            <TableCell align="right">
              Monto
            </TableCell>
            <TableCell align="right">
              Acción
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.id}
              hover
            >
              <TableCell>
                {formatDate(row.fecha)}
              </TableCell>

              <TableCell>
                {row.banco} · {row.cuenta}
              </TableCell>

              <TableCell>
                {row.descripcion}
              </TableCell>

              <TableCell>
                <Chip
                  size="small"
                  color={stateColor(row.estado)}
                  label={row.estado}
                />
              </TableCell>

              <TableCell align="right">
                {money(row.monto)}
              </TableCell>

              <TableCell align="right">
                {row.estado === "PENDIENTE" ? (
                  <Button
                    size="small"
                    onClick={() =>
                      onCandidates(row)
                    }
                  >
                    Buscar pago
                  </Button>
                ) : (
                  <Button
                    size="small"
                    color="error"
                    onClick={() =>
                      onUnmatch(row)
                    }
                  >
                    Desconciliar
                  </Button>
                )}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
