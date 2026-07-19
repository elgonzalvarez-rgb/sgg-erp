import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  Grid,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckIcon from "@mui/icons-material/Check";
import InventoryIcon from "@mui/icons-material/Inventory";
import EmailIcon from "@mui/icons-material/Email";
import PictureAsPdfIcon from "@mui/icons-material/PictureAsPdf";
import SendIcon from "@mui/icons-material/Send";
import {
  useNavigate,
  useParams,
} from "react-router-dom";

import {
  anularOrdenCompra,
  aprobarOrdenCompra,
  enviarOrdenCompra,
  listarRecepcionesCompra,
  obtenerOrdenCompra,
  recibirOrdenCompra,
} from "../../services/purchasingApi";


function money(value) {
  return Number(value || 0).toLocaleString(
    "es-CL",
    {
      style: "currency",
      currency: "CLP",
      maximumFractionDigits: 0,
    },
  );
}


function formatDate(value) {
  if (!value) {
    return "—";
  }

  return new Date(value).toLocaleString(
    "es-CL",
  );
}


function errorMessage(error) {
  return (
    error?.response?.data?.error?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    "No fue posible completar la operación."
  );
}


export default function OrdenCompraDetallePage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [order, setOrder] = useState(null);
  const [receipts, setReceipts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [savingReceipt, setSavingReceipt] =
    useState(false);
  const [receiptOpen, setReceiptOpen] =
    useState(false);
  const [notice, setNotice] = useState(null);
  const [receiptForm, setReceiptForm] = useState({
    documento_referencia: "",
    observaciones: "",
    items: [],
  });

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [orderData, receiptData] =
        await Promise.all([
          obtenerOrdenCompra(id),
          listarRecepcionesCompra(id),
        ]);

      setOrder(orderData);
      setReceipts(
        Array.isArray(receiptData)
          ? receiptData
          : [],
      );
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setLoading(false);
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  const pendingItems = useMemo(() => {
    if (!order?.items) {
      return [];
    }

    return order.items.filter(
      (item) =>
        Number(item.cantidad || 0) -
          Number(
            item.cantidad_recibida || 0,
          ) >
        0.000001,
    );
  }, [order]);

  function openReceipt() {
    setReceiptForm({
      documento_referencia: "",
      observaciones: "",
      items: pendingItems.map((item) => ({
        orden_item_id: item.id,
        descripcion: item.descripcion,
        cantidad_pendiente:
          Number(item.cantidad || 0) -
          Number(
            item.cantidad_recibida || 0,
          ),
        cantidad: 0,
      })),
    });
    setReceiptOpen(true);
  }

  function updateReceiptItem(index, value) {
    setReceiptForm((current) => ({
      ...current,
      items: current.items.map(
        (item, itemIndex) =>
          itemIndex === index
            ? {
                ...item,
                cantidad: value,
              }
            : item,
      ),
    }));
  }

  async function saveReceipt() {
    const items = receiptForm.items
      .filter(
        (item) =>
          Number(item.cantidad || 0) > 0,
      )
      .map((item) => ({
        orden_item_id:
          Number(item.orden_item_id),
        cantidad: Number(item.cantidad),
      }));

    if (!items.length) {
      setNotice({
        severity: "warning",
        message:
          "Ingresa al menos una cantidad recibida.",
      });
      return;
    }

    const invalid = receiptForm.items.some(
      (item) =>
        Number(item.cantidad || 0) >
        Number(item.cantidad_pendiente || 0),
    );

    if (invalid) {
      setNotice({
        severity: "warning",
        message:
          "No puedes recibir una cantidad mayor a la pendiente.",
      });
      return;
    }

    setSavingReceipt(true);

    try {
      await recibirOrdenCompra(id, {
        documento_referencia:
          receiptForm.documento_referencia ||
          null,
        observaciones:
          receiptForm.observaciones || null,
        items,
      });

      setReceiptOpen(false);
      setNotice({
        severity: "success",
        message:
          "Mercadería recibida y stock actualizado.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setSavingReceipt(false);
    }
  }

  async function action(fn, message) {
    try {
      await fn();
      setNotice({
        severity: "success",
        message,
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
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
    return (
      <Alert severity="error">
        Orden no encontrada.
      </Alert>
    );
  }

  const canReceive = [
    "APROBADA",
    "RECIBIDA_PARCIAL",
  ].includes(order.estado);

  return (
    <Box>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() =>
          navigate("/compras/ordenes")
        }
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
        direction={{
          xs: "column",
          md: "row",
        }}
        justifyContent="space-between"
        gap={2}
        sx={{ mb: 3 }}
      >
        <Box>
          <Typography
            variant="h4"
            sx={{ fontWeight: 700 }}
          >
            {order.numero}
          </Typography>

          <Typography color="text.secondary">
            {order.proveedor?.razon_social}
          </Typography>
        </Box>

        <Stack
          direction="row"
          gap={1}
          flexWrap="wrap"
        >
          <Chip label={order.estado} />

          {order.estado === "BORRADOR" && (
            <Button
              variant="contained"
              startIcon={<SendIcon />}
              onClick={() =>
                action(
                  () =>
                    enviarOrdenCompra(id),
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
                  () =>
                    aprobarOrdenCompra(id),
                  "Orden aprobada.",
                )
              }
            >
              Aprobar
            </Button>
          )}

          {canReceive &&
            pendingItems.length > 0 && (
              <Button
                color="primary"
                variant="contained"
                startIcon={<InventoryIcon />}
                onClick={openReceipt}
              >
                Recibir mercadería
              </Button>
            )}

          {![
            "ANULADA",
            "RECIBIDA_TOTAL",
          ].includes(order.estado) && (
            <Button
              color="error"
              variant="outlined"
              onClick={() =>
                action(
                  () =>
                    anularOrdenCompra(id),
                  "Orden anulada.",
                )
              }
            >
              Anular
            </Button>
          )}
        </Stack>
      </Stack>

      <Card sx={{ mb: 3 }}>
        <CardContent>
          <Typography variant="h6">
            Detalle
          </Typography>
          <Divider sx={{ my: 2 }} />

          <Table>
            <TableHead>
              <TableRow>
                <TableCell>
                  Repuesto
                </TableCell>
                <TableCell align="right">
                  Comprado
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
                <TableCell align="right">
                  Total
                </TableCell>
              </TableRow>
            </TableHead>

            <TableBody>
              {order.items.map((item) => {
                const pending =
                  Number(
                    item.cantidad || 0,
                  ) -
                  Number(
                    item.cantidad_recibida ||
                      0,
                  );

                return (
                  <TableRow key={item.id}>
                    <TableCell>
                      {item.repuesto?.codigo} ·{" "}
                      {item.descripcion}
                    </TableCell>

                    <TableCell align="right">
                      {item.cantidad}
                    </TableCell>

                    <TableCell align="right">
                      {item.cantidad_recibida ||
                        0}
                    </TableCell>

                    <TableCell align="right">
                      {Math.max(
                        pending,
                        0,
                      )}
                    </TableCell>

                    <TableCell align="right">
                      {money(
                        item.precio_unitario,
                      )}
                    </TableCell>

                    <TableCell align="right">
                      {money(item.total)}
                    </TableCell>
                  </TableRow>
                );
              })}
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
            <Stack
              direction="row"
              justifyContent="space-between"
            >
              <Typography>
                Subtotal
              </Typography>
              <Typography>
                {money(order.subtotal)}
              </Typography>
            </Stack>

            <Stack
              direction="row"
              justifyContent="space-between"
            >
              <Typography>
                Descuento
              </Typography>
              <Typography>
                {money(order.descuento)}
              </Typography>
            </Stack>

            <Stack
              direction="row"
              justifyContent="space-between"
            >
              <Typography>IVA</Typography>
              <Typography>
                {money(order.iva)}
              </Typography>
            </Stack>

            <Divider />

            <Stack
              direction="row"
              justifyContent="space-between"
            >
              <Typography variant="h6">
                Total
              </Typography>
              <Typography variant="h6">
                {money(order.total)}
              </Typography>
            </Stack>
          </Stack>
        </CardContent>
      </Card>

      <Card>
        <CardContent>
          <Typography variant="h6">
            Historial de recepciones
          </Typography>
          <Divider sx={{ my: 2 }} />

          {!receipts.length ? (
            <Alert severity="info">
              Esta orden aún no tiene
              recepciones de mercadería.
            </Alert>
          ) : (
            <Table>
              <TableHead>
                <TableRow>
                  <TableCell>
                    Recepción
                  </TableCell>
                  <TableCell>
                    Fecha
                  </TableCell>
                  <TableCell>
                    Documento
                  </TableCell>
                  <TableCell align="right">
                    Ítems
                  </TableCell>
                </TableRow>
              </TableHead>

              <TableBody>
                {receipts.map((receipt) => (
                  <TableRow
                    key={receipt.id}
                  >
                    <TableCell>
                      <strong>
                        {receipt.numero}
                      </strong>
                    </TableCell>
                    <TableCell>
                      {formatDate(
                        receipt.fecha_recepcion,
                      )}
                    </TableCell>
                    <TableCell>
                      {receipt.documento_referencia ||
                        "—"}
                    </TableCell>
                    <TableCell align="right">
                      {receipt.items?.length ||
                        0}
                    </TableCell>
                  </TableRow>
                ))}
              </TableBody>
            </Table>
          )}
        </CardContent>
      </Card>

      <Dialog
        open={receiptOpen}
        onClose={() =>
          !savingReceipt &&
          setReceiptOpen(false)
        }
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          Recibir mercadería
        </DialogTitle>

        <DialogContent>
          <Grid
            container
            spacing={2}
            sx={{ mt: 0 }}
          >
            <Grid
              item
              xs={12}
              md={6}
            >
              <TextField
                fullWidth
                label="Documento de referencia"
                placeholder="Factura, guía o folio"
                value={
                  receiptForm.documento_referencia
                }
                onChange={(event) =>
                  setReceiptForm(
                    (current) => ({
                      ...current,
                      documento_referencia:
                        event.target.value,
                    }),
                  )
                }
              />
            </Grid>

            <Grid
              item
              xs={12}
            >
              <Divider />
            </Grid>

            {receiptForm.items.map(
              (item, index) => (
                <Grid
                  item
                  xs={12}
                  key={item.orden_item_id}
                >
                  <Stack
                    direction={{
                      xs: "column",
                      md: "row",
                    }}
                    gap={2}
                    alignItems={{
                      md: "center",
                    }}
                  >
                    <Box sx={{ flex: 1 }}>
                      <Typography
                        sx={{
                          fontWeight: 600,
                        }}
                      >
                        {item.descripcion}
                      </Typography>
                      <Typography
                        variant="body2"
                        color="text.secondary"
                      >
                        Pendiente:{" "}
                        {
                          item.cantidad_pendiente
                        }
                      </Typography>
                    </Box>

                    <TextField
                      type="number"
                      label="Cantidad recibida"
                      value={item.cantidad}
                      slotProps={{

                        htmlInput: {

                          min: 0,

                          max:

                          item.cantidad_pendiente,

                          step: "any",
                        },

                      }}
                      onChange={(event) =>
                        updateReceiptItem(
                          index,
                          event.target.value,
                        )
                      }
                      sx={{ width: 200 }}
                    />
                  </Stack>
                </Grid>
              ),
            )}

            <Grid
              item
              xs={12}
            >
              <TextField
                fullWidth
                multiline
                minRows={3}
                label="Observaciones"
                value={
                  receiptForm.observaciones
                }
                onChange={(event) =>
                  setReceiptForm(
                    (current) => ({
                      ...current,
                      observaciones:
                        event.target.value,
                    }),
                  )
                }
              />
            </Grid>
          </Grid>
        </DialogContent>

        <DialogActions>
          <Button
            disabled={savingReceipt}
            onClick={() =>
              setReceiptOpen(false)
            }
          >
            Cancelar
          </Button>

          <Button
            variant="contained"
            disabled={savingReceipt}
            onClick={saveReceipt}
          >
            {savingReceipt
              ? "Procesando..."
              : "Confirmar recepción"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
