import {
  Alert,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from "@mui/material";

import { money } from "./utils";


export default function SupplierMonthlyTable({
  rows,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen movimientos para el período.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Proveedor</TableCell>
            <TableCell align="right">
              Compras
            </TableCell>
            <TableCell align="right">
              Facturado
            </TableCell>
            <TableCell align="right">
              Pagado
            </TableCell>
            <TableCell align="right">
              Saldo
            </TableCell>
            <TableCell align="right">
              Facturas
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.proveedor_id}
              hover
            >
              <TableCell>
                <strong>{row.proveedor}</strong>
              </TableCell>
              <TableCell align="right">
                {money(row.compras)}
              </TableCell>
              <TableCell align="right">
                {money(row.facturado)}
              </TableCell>
              <TableCell align="right">
                {money(row.pagado)}
              </TableCell>
              <TableCell align="right">
                {money(row.saldo)}
              </TableCell>
              <TableCell align="right">
                {row.facturas}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
