import {
  Alert,
  Button,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";

import {
  money,
  resultColor,
} from "./utils";


export default function MatchDetailDialog({
  match,
  onClose,
}) {
  return (
    <Dialog
      open={Boolean(match)}
      onClose={onClose}
      fullWidth
      maxWidth="lg"
    >
      <DialogTitle>
        Conciliación de factura{" "}
        {match?.factura_folio}
      </DialogTitle>

      <DialogContent>
        {match && (
          <Stack sx={{ gap: 2, mt: 1 }}>
            <Stack
              direction="row"
              gap={1}
              flexWrap="wrap"
            >
              <Chip
                color={resultColor(
                  match.resultado,
                )}
                label={match.resultado}
              />

              <Chip
                variant="outlined"
                label={
                  match.proveedor_coincide
                    ? "Proveedor coincide"
                    : "Proveedor no coincide"
                }
              />

              <Chip
                variant="outlined"
                label={
                  match.recepcion_completa
                    ? "Recepción completa"
                    : "Recepción pendiente"
                }
              />
            </Stack>

            <Stack
              direction={{
                xs: "column",
                md: "row",
              }}
              gap={3}
            >
              <Typography>
                <strong>Factura:</strong>{" "}
                {money(match.factura_total)}
              </Typography>

              <Typography>
                <strong>Orden:</strong>{" "}
                {money(match.orden_total)}
              </Typography>

              <Typography>
                <strong>Recibido:</strong>{" "}
                {money(
                  match.total_recibido_valorizado,
                )}
              </Typography>
            </Stack>

            {match.observaciones?.map(
              (observation) => (
                <Alert
                  severity="warning"
                  key={observation}
                >
                  {observation}
                </Alert>
              ),
            )}

            <Divider />

            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>Repuesto</TableCell>
                  <TableCell align="right">
                    Ordenado
                  </TableCell>
                  <TableCell align="right">
                    Recibido
                  </TableCell>
                  <TableCell align="right">
                    Pendiente
                  </TableCell>
                  <TableCell align="right">
                    Precio
                  </TableCell>
                  <TableCell>Estado</TableCell>
                </TableRow>
              </TableHead>

              <TableBody>
                {match.lineas?.map((line) => (
                  <TableRow
                    key={line.orden_item_id}
                  >
                    <TableCell>
                      {line.codigo} ·{" "}
                      {line.descripcion}
                    </TableCell>
                    <TableCell align="right">
                      {line.cantidad_ordenada}
                    </TableCell>
                    <TableCell align="right">
                      {line.cantidad_recibida}
                    </TableCell>
                    <TableCell align="right">
                      {line.cantidad_pendiente}
                    </TableCell>
                    <TableCell align="right">
                      {money(
                        line.precio_unitario_oc,
                      )}
                    </TableCell>
                    <TableCell>
                      <Chip
                        size="small"
                        color={
                          line.estado_cantidad ===
                          "COMPLETO"
                            ? "success"
                            : line.estado_cantidad ===
                                "EXCESO"
                              ? "error"
                              : "warning"
                        }
                        label={
                          line.estado_cantidad
                        }
                      />
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          </Stack>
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
