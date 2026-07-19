import { useCallback, useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckIcon from "@mui/icons-material/Check";
import SendIcon from "@mui/icons-material/Send";
import { useNavigate, useParams } from "react-router-dom";

import {
  anularOrdenCompra,
  aprobarOrdenCompra,
  enviarOrdenCompra,
  obtenerOrdenCompra,
} from "../../services/purchasingApi";

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

export default function OrdenCompraDetallePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [order, setOrder] = useState(null);
  const [loading, setLoading] = useState(true);
  const [notice, setNotice] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setOrder(await obtenerOrdenCompra(id));
    } catch (error) {
      setNotice({
        severity: "error",
        message:
          error?.response?.data?.detail ||
          "No fue posible cargar la orden.",
      });
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  async function action(fn, message) {
    try {
      setOrder(await fn());
      setNotice({ severity: "success", message });
    } catch (error) {
      setNotice({
        severity: "error",
        message:
          error?.response?.data?.detail ||
          "No fue posible completar la acción.",
      });
    }
  }

  if (loading) {
    return (
      <Stack
        sx={{
          minHeight: "50vh",
          alignItems: "center",
          justifyContent: "center",
        }}
      >
        <CircularProgress />
      </Stack>
    );
  }

  if (!order) {
    return <Alert severity="error">Orden no encontrada.</Alert>;
  }

  return (
    <Box>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate("/compras/ordenes")}
        sx={{ mb: 2 }}
      >
        Volver
      </Button>

      {notice && (
        <Alert
          severity={notice.severity}
          onClose={() => setNotice(null)}
          sx={{ mb: 2 }}
        >
          {notice.message}
        </Alert>
      )}

      <Stack
        direction={{ xs: "column", md: "row" }}
        justifyContent="space-between"
        gap={2}
        sx={{ mb: 3 }}
      >
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>
            {order.numero}
          </Typography>
          <Typography color="text.secondary">
            {order.proveedor?.razon_social}
          </Typography>
        </Box>

        <Stack direction="row" gap={1} flexWrap="wrap">
          <Chip label={order.estado} />

          {order.estado === "BORRADOR" && (
            <Button
              variant="contained"
              startIcon={<SendIcon />}
              onClick={() =>
                action(
                  () => enviarOrdenCompra(id),
                  "Orden enviada.",
                )
              }
            >
              Enviar
            </Button>
          )}

          {order.estado === "ENVIADA" && (
            <Button
              color="success"
              variant="contained"
              startIcon={<CheckIcon />}
              onClick={() =>
                action(
                  () => aprobarOrdenCompra(id),
                  "Orden aprobada.",
                )
              }
            >
              Aprobar
            </Button>
          )}

          {!["ANULADA"].includes(order.estado) && (
            <Button
              color="error"
              variant="outlined"
              onClick={() =>
                action(
                  () => anularOrdenCompra(id),
                  "Orden anulada.",
                )
              }
            >
              Anular
            </Button>
          )}
        </Stack>
      </Stack>

      <Card>
        <CardContent>
          <Typography variant="h6">Detalle</Typography>
          <Divider sx={{ my: 2 }} />

          <Table>
            <TableHead>
              <TableRow>
                <TableCell>Repuesto</TableCell>
                <TableCell align="right">Cantidad</TableCell>
                <TableCell align="right">Precio</TableCell>
                <TableCell align="right">Descuento</TableCell>
                <TableCell align="right">Total</TableCell>
              </TableRow>
            </TableHead>
            <TableBody>
              {order.items.map((item) => (
                <TableRow key={item.id}>
                  <TableCell>
                    {item.repuesto?.codigo} · {item.descripcion}
                  </TableCell>
                  <TableCell align="right">
                    {item.cantidad}
                  </TableCell>
                  <TableCell align="right">
                    {money(item.precio_unitario)}
                  </TableCell>
                  <TableCell align="right">
                    {money(item.descuento)}
                  </TableCell>
                  <TableCell align="right">
                    {money(item.total)}
                  </TableCell>
                </TableRow>
              ))}
            </TableBody>
          </Table>

          <Stack
            sx={{
              mt: 3,
              ml: "auto",
              maxWidth: 360,
              gap: 1,
            }}
          >
            <Stack direction="row" justifyContent="space-between">
              <Typography>Subtotal</Typography>
              <Typography>{money(order.subtotal)}</Typography>
            </Stack>
            <Stack direction="row" justifyContent="space-between">
              <Typography>Descuento</Typography>
              <Typography>{money(order.descuento)}</Typography>
            </Stack>
            <Stack direction="row" justifyContent="space-between">
              <Typography>IVA</Typography>
              <Typography>{money(order.iva)}</Typography>
            </Stack>
            <Divider />
            <Stack direction="row" justifyContent="space-between">
              <Typography variant="h6">Total</Typography>
              <Typography variant="h6">
                {money(order.total)}
              </Typography>
            </Stack>
          </Stack>
        </CardContent>
      </Card>
    </Box>
  );
}
