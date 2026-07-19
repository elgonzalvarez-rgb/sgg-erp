import {
  Alert,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
} from "@mui/material";

import {
  formatDate,
  money,
} from "./utils";


export default function CandidateDialog({
  transaction,
  candidates,
  onClose,
  onMatch,
}) {
  return (
    <Dialog
      open={Boolean(transaction)}
      onClose={onClose}
      fullWidth
      maxWidth="lg"
    >
      <DialogTitle>
        Candidatos de conciliación
      </DialogTitle>

      <DialogContent>
        {!candidates.length ? (
          <Alert severity="info">
            No se encontraron pagos candidatos.
          </Alert>
        ) : (
          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Pago</TableCell>
                <TableCell>Factura</TableCell>
                <TableCell>Proveedor</TableCell>
                <TableCell>Fecha</TableCell>
                <TableCell align="right">
                  Monto
                </TableCell>
                <TableCell align="right">
                  Diferencia
                </TableCell>
                <TableCell align="right">
                  Puntaje
                </TableCell>
                <TableCell align="right">
                  Acción
                </TableCell>
              </TableRow>
            </TableHead>

            <TableBody>
              {candidates.map((item) => (
                <TableRow key={item.pago_id}>
                  <TableCell>
                    {item.numero_pago}
                  </TableCell>
                  <TableCell>
                    {item.factura_folio}
                  </TableCell>
                  <TableCell>
                    {item.proveedor}
                  </TableCell>
                  <TableCell>
                    {formatDate(item.fecha_pago)}
                  </TableCell>
                  <TableCell align="right">
                    {money(item.monto)}
                  </TableCell>
                  <TableCell align="right">
                    {money(
                      item.diferencia_monto,
                    )}
                  </TableCell>
                  <TableCell align="right">
                    {item.puntaje}
                  </TableCell>
                  <TableCell align="right">
                    <Button
                      variant="contained"
                      size="small"
                      onClick={() =>
                        onMatch(item)
                      }
                    >
                      Conciliar
                    </Button>
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>
        )}
      </DialogContent>

      <DialogActions>
        <Button onClick={onClose}>
          Cerrar
        </Button>
      </DialogActions>
    </Dialog>
  );
}
