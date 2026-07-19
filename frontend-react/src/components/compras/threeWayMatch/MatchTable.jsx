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
import VisibilityIcon from "@mui/icons-material/Visibility";

import {
  money,
  resultColor,
} from "./utils";


export default function MatchTable({
  rows,
  onView,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen facturas para conciliar.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Factura</TableCell>
            <TableCell>Orden</TableCell>
            <TableCell>Resultado</TableCell>
            <TableCell align="right">
              Factura
            </TableCell>
            <TableCell align="right">
              Orden
            </TableCell>
            <TableCell align="right">
              Recibido
            </TableCell>
            <TableCell align="right">
              Dif. OC
            </TableCell>
            <TableCell align="right">
              Detalle
            </TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.factura_id}
              hover
            >
              <TableCell>
                <strong>
                  {row.factura_folio}
                </strong>
              </TableCell>

              <TableCell>
                {row.orden_numero || "Sin OC"}
              </TableCell>

              <TableCell>
                <Chip
                  size="small"
                  color={resultColor(
                    row.resultado,
                  )}
                  label={row.resultado}
                />
              </TableCell>

              <TableCell align="right">
                {money(row.factura_total)}
              </TableCell>

              <TableCell align="right">
                {money(row.orden_total)}
              </TableCell>

              <TableCell align="right">
                {money(
                  row.total_recibido_valorizado,
                )}
              </TableCell>

              <TableCell align="right">
                {money(
                  row.diferencia_factura_oc,
                )}
              </TableCell>

              <TableCell align="right">
                <Button
                  size="small"
                  startIcon={<VisibilityIcon />}
                  onClick={() => onView(row)}
                >
                  Revisar
                </Button>
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
