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


export default function SupplierExposureTable({
  rows,
}) {
  if (!rows.length) {
    return (
      <Alert severity="success">
        No hay proveedores con deuda.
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
              Facturas
            </TableCell>
            <TableCell align="right">
              Pendiente
            </TableCell>
            <TableCell align="right">
              Vencido
            </TableCell>
            <TableCell align="right">
              Programado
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
                <Chip
                  size="small"
                  label={row.facturas_abiertas}
                />
              </TableCell>

              <TableCell align="right">
                {money(row.pendiente)}
              </TableCell>

              <TableCell align="right">
                {money(row.vencido)}
              </TableCell>

              <TableCell align="right">
                {money(row.programado)}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
