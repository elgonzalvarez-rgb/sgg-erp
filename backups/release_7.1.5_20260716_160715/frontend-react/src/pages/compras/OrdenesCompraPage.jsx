import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Autocomplete,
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
  IconButton,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import DeleteIcon from "@mui/icons-material/Delete";
import VisibilityIcon from "@mui/icons-material/Visibility";
import { useNavigate } from "react-router-dom";

import { obtenerRepuestos } from "../../services/inventarioApi";
import {
  crearOrdenCompra,
  listarOrdenesCompra,
  listarProveedores,
} from "../../services/purchasingApi";

import "../../styles/financeVisual.css";
const EMPTY_ITEM = {
  repuesto_id: "",
  descripcion: "",
  cantidad: 1,
  precio_unitario: 0,
  descuento: 0,
};

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

export default function OrdenesCompraPage() {
  const navigate = useNavigate();
  const [orders, setOrders] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [parts, setParts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [open, setOpen] = useState(false);
  const [notice, setNotice] = useState(null);
  const [form, setForm] = useState({
    proveedor_id: "",
    fecha_entrega_estimada: "",
    observaciones: "",
    descuento: 0,
    items: [{ ...EMPTY_ITEM }],
  });

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [orderData, supplierData, partData] = await Promise.all([
        listarOrdenesCompra(),
        listarProveedores({ active_only: true }),
        obtenerRepuestos(),
      ]);
      setOrders(Array.isArray(orderData) ? orderData : []);
      setSuppliers(Array.isArray(supplierData) ? supplierData : []);
      setParts(Array.isArray(partData) ? partData : []);
    } catch (error) {
      setNotice({
        severity: "error",
        message:
          error?.response?.data?.detail ||
          "No fue posible cargar compras.",
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const totalPreview = useMemo(() => {
    const subtotal = form.items.reduce(
      (sum, item) =>
        sum +
        Math.max(
          Number(item.cantidad || 0) *
            Number(item.precio_unitario || 0) -
            Number(item.descuento || 0),
          0,
        ),
      0,
    );
    const discount = Math.min(
      Number(form.descuento || 0),
      subtotal,
    );
    return (subtotal - discount) * 1.19;
  }, [form]);

  function updateItem(index, patch) {
    setForm((current) => ({
      ...current,
      items: current.items.map((item, itemIndex) =>
        itemIndex === index ? { ...item, ...patch } : item,
      ),
    }));
  }

  async function save() {
    if (!form.proveedor_id) {
      setNotice({
        severity: "warning",
        message: "Selecciona un proveedor.",
      });
      return;
    }

    if (
      form.items.some(
        (item) =>
          !item.repuesto_id ||
          !item.descripcion.trim() ||
          Number(item.cantidad) <= 0,
      )
    ) {
      setNotice({
        severity: "warning",
        message: "Completa correctamente todos los ítems.",
      });
      return;
    }

    setSaving(true);
    try {
      const created = await crearOrdenCompra({
        proveedor_id: Number(form.proveedor_id),
        fecha_entrega_estimada:
          form.fecha_entrega_estimada || null,
        observaciones: form.observaciones || null,
        descuento: Number(form.descuento || 0),
        items: form.items.map((item) => ({
          ...item,
          repuesto_id: Number(item.repuesto_id),
          cantidad: Number(item.cantidad),
          precio_unitario: Number(item.precio_unitario),
          descuento: Number(item.descuento || 0),
        })),
      });
      setOpen(false);
      navigate(`/compras/ordenes/${created.id}`);
    } catch (error) {
      setNotice({
        severity: "error",
        message:
          error?.response?.data?.detail ||
          "No fue posible crear la orden.",
      });
    } finally {
      setSaving(false);
    }
  }

  return (
    <Box className="sgg-finance-page">
      <Stack
        direction={{ xs: "column", md: "row" }}
        justifyContent="space-between"
        gap={2}
        sx={{ mb: 3 }}
      >
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>
            Órdenes de compra
          </Typography>
          <Typography color="text.secondary">
            Abastecimiento, aprobación y seguimiento de compras.
          </Typography>
        </Box>

        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setOpen(true)}
        >
          Nueva orden
        </Button>
      </Stack>

      {notice && (
        <Alert
          severity={notice.severity}
          onClose={() => setNotice(null)}
          sx={{ mb: 2 }}
        >
          {notice.message}
        </Alert>
      )}

      <Card>
        <CardContent>
          {loading ? (
            <Stack
              sx={{
                minHeight: 220,
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <CircularProgress />
            </Stack>
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Número</TableCell>
                    <TableCell>Proveedor</TableCell>
                    <TableCell>Fecha</TableCell>
                    <TableCell>Estado</TableCell>
                    <TableCell align="right">Total</TableCell>
                    <TableCell align="right">Detalle</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {orders.map((order) => (
                    <TableRow key={order.id} hover>
                      <TableCell>
                        <strong>{order.numero}</strong>
                      </TableCell>
                      <TableCell>
                        {order.proveedor?.razon_social}
                      </TableCell>
                      <TableCell>
                        {new Date(order.fecha_emision).toLocaleDateString(
                          "es-CL",
                        )}
                      </TableCell>
                      <TableCell>
                        <Chip size="small" label={order.estado} />
                      </TableCell>
                      <TableCell align="right">
                        {money(order.total)}
                      </TableCell>
                      <TableCell align="right">
                        <IconButton
                          onClick={() =>
                            navigate(`/compras/ordenes/${order.id}`)
                          }
                        >
                          <VisibilityIcon />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>

      <Dialog
        open={open}
        onClose={() => !saving && setOpen(false)}
        fullWidth
        maxWidth="lg"
      >
        <DialogTitle>Nueva orden de compra</DialogTitle>
        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 0 }}>
            <Grid size={{ xs: 12, md: 6 }}>
              <Autocomplete
                options={suppliers}
                getOptionLabel={(item) =>
                  `${item.razon_social} · ${item.rut}`
                }
                onChange={(_, value) =>
                  setForm((current) => ({
                    ...current,
                    proveedor_id: value?.id || "",
                  }))
                }
                renderInput={(params) => (
                  <TextField
                    {...params}
                    required
                    label="Proveedor"
                  />
                )}
              />
            </Grid>

            <Grid size={{ xs: 12, md: 3 }}>
              <TextField
                fullWidth
                type="date"
                label="Entrega estimada"
                InputLabelProps={{ shrink: true }}
                value={form.fecha_entrega_estimada}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    fecha_entrega_estimada: event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12, md: 3 }}>
              <TextField
                fullWidth
                type="number"
                label="Descuento general"
                value={form.descuento}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    descuento: event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12 }}>
              <Divider sx={{ my: 1 }} />
              <Typography variant="h6">Ítems</Typography>
            </Grid>

            {form.items.map((item, index) => (
              <Grid size={{ xs: 12 }} key={index}>
                <Stack
                  direction={{ xs: "column", md: "row" }}
                  gap={1}
                >
                  <Autocomplete
                    sx={{ flex: 1 }}
                    options={parts}
                    getOptionLabel={(part) =>
                      `${part.codigo} · ${part.nombre}`
                    }
                    onChange={(_, part) =>
                      updateItem(index, {
                        repuesto_id: part?.id || "",
                        descripcion: part?.nombre || "",
                        precio_unitario:
                          part?.costo || part?.precio || 0,
                      })
                    }
                    renderInput={(params) => (
                      <TextField {...params} label="Repuesto" />
                    )}
                  />

                  <TextField
                    sx={{ width: 120 }}
                    type="number"
                    label="Cantidad"
                    value={item.cantidad}
                    onChange={(event) =>
                      updateItem(index, {
                        cantidad: event.target.value,
                      })
                    }
                  />

                  <TextField
                    sx={{ width: 160 }}
                    type="number"
                    label="Precio"
                    value={item.precio_unitario}
                    onChange={(event) =>
                      updateItem(index, {
                        precio_unitario: event.target.value,
                      })
                    }
                  />

                  <TextField
                    sx={{ width: 140 }}
                    type="number"
                    label="Descuento"
                    value={item.descuento}
                    onChange={(event) =>
                      updateItem(index, {
                        descuento: event.target.value,
                      })
                    }
                  />

                  <IconButton
                    color="error"
                    disabled={form.items.length === 1}
                    onClick={() =>
                      setForm((current) => ({
                        ...current,
                        items: current.items.filter(
                          (_, itemIndex) => itemIndex !== index,
                        ),
                      }))
                    }
                  >
                    <DeleteIcon />
                  </IconButton>
                </Stack>
              </Grid>
            ))}

            <Grid size={{ xs: 12 }}>
              <Button
                startIcon={<AddIcon />}
                onClick={() =>
                  setForm((current) => ({
                    ...current,
                    items: [...current.items, { ...EMPTY_ITEM }],
                  }))
                }
              >
                Agregar ítem
              </Button>
            </Grid>

            <Grid size={{ xs: 12 }}>
              <TextField
                fullWidth
                multiline
                minRows={3}
                label="Observaciones"
                value={form.observaciones}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    observaciones: event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12 }}>
              <Alert severity="info">
                Total estimado con IVA: {money(totalPreview)}
              </Alert>
            </Grid>
          </Grid>
        </DialogContent>

        <DialogActions>
          <Button
            disabled={saving}
            onClick={() => setOpen(false)}
          >
            Cancelar
          </Button>
          <Button
            variant="contained"
            disabled={saving}
            onClick={save}
          >
            {saving ? "Guardando..." : "Crear orden"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
