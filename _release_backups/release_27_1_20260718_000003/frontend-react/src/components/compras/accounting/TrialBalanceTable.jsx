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

import { money } from "./utils";


export default function TrialBalanceTable({
  data,
}) {
  const rows = Array.isArray(
    data?.cuentas,
  )
    ? data.cuentas
    : [];

  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen movimientos contabilizados
        para el período.
      </Alert>
    );
  }

  return (
    <>
      <Alert
        severity={
          data?.resumen?.cuadrado
            ? "success"
            : "error"
        }
        sx={{ mb: 2 }}
      >
        Balance{" "}
        {data?.resumen?.cuadrado
          ? "cuadrado"
          : "descuadrado"}{" "}
        · Diferencia:{" "}
        {formatCurrency(
          data?.resumen?.diferencia,
        )}
      </Alert>

      <TableContainer>
        <Table>
          <TableHead>
            <TableRow>
              <TableCell>Cuenta</TableCell>
              <TableCell>Tipo</TableCell>
              <TableCell align="right">
                Débitos
              </TableCell>
              <TableCell align="right">
                Créditos
              </TableCell>
              <TableCell align="right">
                Saldo deudor
              </TableCell>
              <TableCell align="right">
                Saldo acreedor
              </TableCell>
            </TableRow>
          </TableHead>

          <TableBody>
            {rows.map((row) => (
              <TableRow
                key={row.cuenta_id}
                hover
              >
                <TableCell>
                  <strong>
                    {row.codigo}
                  </strong>{" "}
                  · {row.nombre}
                </TableCell>
                <TableCell>
                  <Chip
                    size="small"
                    label={row.tipo}
                  />
                </TableCell>
                <TableCell align="right">
                  {formatCurrency(row.debitos)}
                </TableCell>
                <TableCell align="right">
                  {formatCurrency(row.creditos)}
                </TableCell>
                <TableCell align="right">
                  {formatCurrency(
                    row.saldo_deudor,
                  )}
                </TableCell>
                <TableCell align="right">
                  {formatCurrency(
                    row.saldo_acreedor,
                  )}
                </TableCell>
              </TableRow>
            ))}
          </TableBody>
        </Table>
      </TableContainer>
    </>
  );
}
