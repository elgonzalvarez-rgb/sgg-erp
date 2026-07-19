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
} from "./utils";


export default function EntriesTable({
  rows,
  onPost,
  onCancel,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen asientos contables.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Número</TableCell>
            <TableCell>Fecha</TableCell>
            <TableCell>Glosa</TableCell>
            <TableCell>Estado</TableCell>
            <TableCell align="right">
              Debe
            </TableCell>
            <TableCell align="right">
              Haber
            </TableCell>
            <TableCell align="right">
              Acciones
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => {
            const debit = row.lineas.reduce(
              (total, line) =>
                total + Number(line.debe),
              0,
            );
            const credit = row.lineas.reduce(
              (total, line) =>
                total + Number(line.haber),
              0,
            );

            return (
              <TableRow
                key={row.id}
                hover
              >
                <TableCell>
                  <strong>{row.numero}</strong>
                </TableCell>
                <TableCell>
                  {formatDate(row.fecha)}
                </TableCell>
                <TableCell>
                  {row.glosa}
                </TableCell>
                <TableCell>
                  <Chip
                    size="small"
                    color={
                      row.estado ===
                      "CONTABILIZADO"
                        ? "success"
                        : row.estado ===
                            "ANULADO"
                          ? "default"
                          : "warning"
                    }
                    label={row.estado}
                  />
                </TableCell>
                <TableCell align="right">
                  {formatCurrency(debit)}
                </TableCell>
                <TableCell align="right">
                  {formatCurrency(credit)}
                </TableCell>
                <TableCell align="right">
                  {row.estado ===
                    "BORRADOR" && (
                    <>
                      <Button
                        size="small"
                        color="success"
                        onClick={() =>
                          onPost(row)
                        }
                      >
                        Contabilizar
                      </Button>
                      <Button
                        size="small"
                        color="error"
                        onClick={() =>
                          onCancel(row)
                        }
                      >
                        Anular
                      </Button>
                    </>
                  )}
                </TableCell>
              </TableRow>
            );
          })}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
