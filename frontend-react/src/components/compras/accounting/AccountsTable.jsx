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


export default function AccountsTable({
  rows,
}) {
  if (!rows.length) {
    return (
      <Alert severity="info">
        No existen cuentas contables.
      </Alert>
    );
  }

  return (
    <TableContainer>
      <Table>
        <TableHead>
          <TableRow>
            <TableCell>Código</TableCell>
            <TableCell>Nombre</TableCell>
            <TableCell>Tipo</TableCell>
            <TableCell>Naturaleza</TableCell>
            <TableCell>Movimientos</TableCell>
          </TableRow>
        </TableHead>

        <TableBody>
          {rows.map((row) => (
            <TableRow
              key={row.id}
              hover
            >
              <TableCell>
                <strong>{row.codigo}</strong>
              </TableCell>
              <TableCell>
                {row.nombre}
              </TableCell>
              <TableCell>
                <Chip
                  size="small"
                  label={row.tipo}
                />
              </TableCell>
              <TableCell>
                {row.naturaleza}
              </TableCell>
              <TableCell>
                {row.permite_movimientos
                  ? "Sí"
                  : "No"}
              </TableCell>
            </TableRow>
          ))}
        </TableBody>
      </Table>
    </TableContainer>
  );
}
