import {
  Alert,
  Button,
  Chip,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
} from "@mui/material";
import CheckIcon from "@mui/icons-material/Check";
import CloseIcon from "@mui/icons-material/Close";
import PaymentsIcon from "@mui/icons-material/Payments";

import {
  formatDate,
  money,
  stateColor,
} from "./utils";


export default function ScheduleTable({
  rows,
  onApprove,
  onReject,
  onExecute,
  onCancel,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen pagos programados.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Número</TableCell>
            <TableCell>Factura</TableCell>
            <TableCell>Proveedor</TableCell>
            <TableCell>Fecha</TableCell>
            <TableCell>Estado</TableCell>
            <TableCell align="right">
              Monto
            </TableCell>
            <TableCell align="right">
              Acciones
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
                <strong>{row.numero}</strong>
              </TableCell>

              <TableCell>
                {row.factura?.folio}
              </TableCell>

              <TableCell>
                {
                  row.factura?.proveedor
                    ?.razon_social
                }
              </TableCell>

              <TableCell>
                {formatDate(
                  row.fecha_programada,
                )}
              </TableCell>

              <TableCell>
                <Chip
                  size="small"
                  color={stateColor(
                    row.estado,
                  )}
                  label={row.estado}
                />
              </TableCell>

              <TableCell align="right">
                {money(
                  row.monto_programado,
                )}
              </TableCell>

              <TableCell align="right">
                <Stack
                  direction="row"
                  gap={0.5}
                  justifyContent="flex-end"
                  flexWrap="wrap"
                >
                  {row.estado ===
                    "PENDIENTE_APROBACION" && (
                    <>
                      <Button
                        size="small"
                        color="success"
                        startIcon={
                          <CheckIcon />
                        }
                        onClick={() =>
                          onApprove(row)
                        }
                      >
                        Aprobar
                      </Button>

                      <Button
                        size="small"
                        color="error"
                        startIcon={
                          <CloseIcon />
                        }
                        onClick={() =>
                          onReject(row)
                        }
                      >
                        Rechazar
                      </Button>
                    </>
                  )}

                  {row.estado ===
                    "APROBADA" && (
                    <Button
                      size="small"
                      variant="contained"
                      startIcon={
                        <PaymentsIcon />
                      }
                      onClick={() =>
                        onExecute(row)
                      }
                    >
                      Ejecutar
                    </Button>
                  )}

                  {[
                    "PENDIENTE_APROBACION",
                    "APROBADA",
                  ].includes(row.estado) && (
                    <Button
                      size="small"
                      color="error"
                      onClick={() =>
                        onCancel(row)
                      }
                    >
                      Anular
                    </Button>
                  )}
                </Stack>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
