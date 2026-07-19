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
  Typography,
} from "@mui/material";
import PaymentsIcon from "@mui/icons-material/Payments";

import {
  formatDate,
  money,
  stateColor,
} from "./utils";


export default function InvoiceTable({
  invoices,
  onPay,
  onCancel,
}) {
  if (!invoices.length) {
    return (
      <Alert severity="info">
        No existen facturas registradas.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Documento</TableCell>
            <TableCell>Proveedor</TableCell>
            <TableCell>Vencimiento</TableCell>
            <TableCell>Estado</TableCell>
            <TableCell align="right">
              Total
            </TableCell>
            <TableCell align="right">
              Pagado
            </TableCell>
            <TableCell align="right">
              Saldo
            </TableCell>
            <TableCell align="right">
              Acciones
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {invoices.map((invoice) => (
            <TableRow
              key={invoice.id}
              hover
            >
              <TableCell>
                <strong>{invoice.folio}</strong>

                <Typography
                  variant="caption"
                  display="block"
                  color="text.secondary"
                >
                  {invoice.numero_interno}
                </Typography>
              </TableCell>

              <TableCell>
                {
                  invoice.proveedor
                    ?.razon_social
                }
              </TableCell>

              <TableCell>
                {formatDate(
                  invoice.fecha_vencimiento,
                )}
              </TableCell>

              <TableCell>
                <Chip
                  size="small"
                  color={stateColor(
                    invoice.estado,
                  )}
                  label={invoice.estado}
                />
              </TableCell>

              <TableCell align="right">
                {money(invoice.total)}
              </TableCell>

              <TableCell align="right">
                {money(invoice.pagado)}
              </TableCell>

              <TableCell align="right">
                <strong>
                  {money(invoice.saldo)}
                </strong>
              </TableCell>

              <TableCell align="right">
                {![
                  "PAGADA",
                  "ANULADA",
                ].includes(invoice.estado) && (
                  <Button
                    size="small"
                    startIcon={<PaymentsIcon />}
                    onClick={() =>
                      onPay(invoice)
                    }
                  >
                    Pagar
                  </Button>
                )}

                {!invoice.pagos?.length &&
                  invoice.estado !==
                    "ANULADA" && (
                    <Button
                      size="small"
                      color="error"
                      onClick={() =>
                        onCancel(invoice)
                      }
                    >
                      Anular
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
