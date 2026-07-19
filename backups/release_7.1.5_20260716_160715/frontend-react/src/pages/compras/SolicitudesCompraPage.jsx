import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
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
  FormControl,
  Grid,
  IconButton,
  InputLabel,
  MenuItem,
  Select,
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
import CheckIcon from "@mui/icons-material/Check";
import DeleteIcon from "@mui/icons-material/Delete";
import SendIcon from "@mui/icons-material/Send";
import ShoppingCartCheckoutIcon from "@mui/icons-material/ShoppingCartCheckout";
import VisibilityIcon from "@mui/icons-material/Visibility";

import {
  obtenerRepuestos,
} from "../../services/inventarioApi";
import {
  anularSolicitudCompra,
  aprobarSolicitudCompra,
  convertirSolicitudCompra,
  crearSolicitudCompra,
  enviarSolicitudCompra,
  listarProveedores,
  listarSolicitudesCompra,
  rechazarSolicitudCompra,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
const EMPTY_ITEM = {
  repuesto_id: "",
  descripcion: "",
  cantidad: 1,
  observaciones: "",
  urgencia: "NORMAL",
};


function errorMessage(error) {
  return (
    error?.response?.data?.error?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    "No fue posible completar la operación."
  );
}


function statusColor(status) {
  const colors = {
    BORRADOR: "default",
    SOLICITADA: "info",
    APROBADA: "success",
    RECHAZADA: "error",
    CONVERTIDA_OC: "primary",
    ANULADA: "default",
  };

  return colors[status] || "default";
}


export default function SolicitudesCompraPage() {
  const [items, setItems] = useState([]);
  const [parts, setParts] = useState([]);
  const [suppliers, setSuppliers] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [createOpen, setCreateOpen] = useState(false);
  const [detail, setDetail] = useState(null);
  const [convertOpen, setConvertOpen] = useState(false);
  const [notice, setNotice] = useState(null);
  const [form, setForm] = useState({
    prioridad: "NORMAL",
    centro_costo: "",
    motivo: "",
    observaciones: "",
    items: [{ ...EMPTY_ITEM }],
  });
  const [conversion, setConversion] = useState({
    proveedor_id: "",
    fecha_entrega_estimada: "",
    observaciones: "",
  });

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [
        requestData,
        partData,
        supplierData,
      ] = await Promise.all([
        listarSolicitudesCompra(),
        obtenerRepuestos(),
        listarProveedores({
          active_only: true,
        }),
      ]);

      setItems(
        Array.isArray(requestData)
          ? requestData
          : [],
      );
      setParts(
        Array.isArray(partData)
          ? partData
          : [],
      );
      setSuppliers(
        Array.isArray(supplierData)
          ? supplierData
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
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const summary = useMemo(() => {
    return items.reduce(
      (accumulator, item) => {
        accumulator[item.estado] =
          (accumulator[item.estado] || 0) + 1;
        return accumulator;
      },
      {},
    );
  }, [items]);

  function updateItem(index, patch) {
    setForm((current) => ({
      ...current,
      items: current.items.map(
        (item, itemIndex) =>
          itemIndex === index
            ? { ...item, ...patch }
            : item,
      ),
    }));
  }

  async function create() {
    if (form.motivo.trim().length < 5) {
      setNotice({
        severity: "warning",
        message:
          "Describe el motivo de la solicitud.",
      });
      return;
    }

    if (
      form.items.some(
        (item) =>
          !item.repuesto_id ||
          Number(item.cantidad) <= 0,
      )
    ) {
      setNotice({
        severity: "warning",
        message:
          "Completa correctamente todos los ítems.",
      });
      return;
    }

    setSaving(true);

    try {
      await crearSolicitudCompra({
        prioridad: form.prioridad,
        centro_costo:
          form.centro_costo.trim() || null,
        motivo: form.motivo.trim(),
        observaciones:
          form.observaciones.trim() || null,
        items: form.items.map((item) => ({
          repuesto_id: Number(
            item.repuesto_id,
          ),
          descripcion:
            item.descripcion.trim(),
          cantidad: Number(item.cantidad),
          observaciones:
            item.observaciones.trim() ||
            null,
          urgencia: item.urgencia,
        })),
      });

      setCreateOpen(false);
      setForm({
        prioridad: "NORMAL",
        centro_costo: "",
        motivo: "",
        observaciones: "",
        items: [{ ...EMPTY_ITEM }],
      });
      setNotice({
        severity: "success",
        message:
          "Solicitud creada correctamente.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setSaving(false);
    }
  }

  async function runAction(
    action,
    successMessage,
  ) {
    try {
      const updated = await action();
      setDetail(updated);
      setNotice({
        severity: "success",
        message: successMessage,
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    }
  }

  async function reject() {
    const reason = window.prompt(
      "Motivo del rechazo:",
    );

    if (!reason || reason.trim().length < 5) {
      return;
    }

    await runAction(
      () =>
        rechazarSolicitudCompra(
          detail.id,
          reason.trim(),
        ),
      "Solicitud rechazada.",
    );
  }

  async function convert() {
    if (!conversion.proveedor_id) {
      setNotice({
        severity: "warning",
        message: "Selecciona un proveedor.",
      });
      return;
    }

    setSaving(true);

    try {
      const updated =
        await convertirSolicitudCompra(
          detail.id,
          {
            proveedor_id: Number(
              conversion.proveedor_id,
            ),
            fecha_entrega_estimada:
              conversion.fecha_entrega_estimada ||
              null,
            observaciones:
              conversion.observaciones.trim() ||
              null,
          },
        );

      setDetail(updated);
      setConvertOpen(false);
      setNotice({
        severity: "success",
        message:
          "Solicitud convertida en orden de compra.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setSaving(false);
    }
  }

  return (
    <Box className="sgg-finance-page">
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
            Solicitudes de compra
          </Typography>
          <Typography color="text.secondary">
            Solicitud, aprobación y conversión
            controlada a orden de compra.
          </Typography>
        </Box>

        <Button
          variant="contained"
          startIcon={<AddIcon />}
          onClick={() => setCreateOpen(true)}
        >
          Nueva solicitud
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

      <Grid
        container
        spacing={2}
        sx={{ mb: 3 }}
      >
        {[
          ["Borradores", summary.BORRADOR || 0],
          ["Solicitadas", summary.SOLICITADA || 0],
          ["Aprobadas", summary.APROBADA || 0],
          [
            "Convertidas",
            summary.CONVERTIDA_OC || 0,
          ],
        ].map(([label, value]) => (
          <Grid size={{ xs: 6, md: 3 }}
            key={label}
          >
            <Card>
              <CardContent>
                <Typography
                  color="text.secondary"
                  variant="body2"
                >
                  {label}
                </Typography>
                <Typography
                  variant="h4"
                  sx={{ fontWeight: 700 }}
                >
                  {value}
                </Typography>
              </CardContent>
            </Card>
          </Grid>
        ))}
      </Grid>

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
                    <TableCell>Motivo</TableCell>
                    <TableCell>
                      Prioridad
                    </TableCell>
                    <TableCell>Estado</TableCell>
                    <TableCell>Ítems</TableCell>
                    <TableCell align="right">
                      Detalle
                    </TableCell>
                  </TableRow>
                </TableHead>

                <TableBody>
                  {items.map((item) => (
                    <TableRow
                      key={item.id}
                      hover
                    >
                      <TableCell>
                        <strong>
                          {item.numero}
                        </strong>
                      </TableCell>
                      <TableCell>
                        {item.motivo}
                      </TableCell>
                      <TableCell>
                        <Chip
                          size="small"
                          color={
                            item.prioridad ===
                            "CRITICA"
                              ? "error"
                              : item.prioridad ===
                                  "ALTA"
                                ? "warning"
                                : "default"
                          }
                          label={item.prioridad}
                        />
                      </TableCell>
                      <TableCell>
                        <Chip
                          size="small"
                          color={statusColor(
                            item.estado,
                          )}
                          label={item.estado}
                        />
                      </TableCell>
                      <TableCell>
                        {item.items?.length || 0}
                      </TableCell>
                      <TableCell align="right">
                        <IconButton
                          onClick={() =>
                            setDetail(item)
                          }
                        >
                          <VisibilityIcon />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))}

                  {!items.length && (
                    <TableRow>
                      <TableCell colSpan={6}>
                        <Alert severity="info">
                          No existen solicitudes.
                        </Alert>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>

      <Dialog
        open={createOpen}
        onClose={() =>
          !saving && setCreateOpen(false)
        }
        fullWidth
        maxWidth="lg"
      >
        <DialogTitle>
          Nueva solicitud de compra
        </DialogTitle>

        <DialogContent>
          <Grid
            container
            spacing={2}
            sx={{ mt: 0 }}
          >
            <Grid size={{ xs: 12, md: 3 }}>
              <FormControl fullWidth>
                <InputLabel>
                  Prioridad
                </InputLabel>
                <Select
                  value={form.prioridad}
                  label="Prioridad"
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      prioridad:
                        event.target.value,
                    }))
                  }
                >
                  <MenuItem value="NORMAL">
                    Normal
                  </MenuItem>
                  <MenuItem value="ALTA">
                    Alta
                  </MenuItem>
                  <MenuItem value="CRITICA">
                    Crítica
                  </MenuItem>
                </Select>
              </FormControl>
            </Grid>

            <Grid size={{ xs: 12, md: 4 }}>
              <TextField
                fullWidth
                label="Centro de costo"
                value={form.centro_costo}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    centro_costo:
                      event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12, md: 5 }}>
              <TextField
                fullWidth
                required
                label="Motivo"
                value={form.motivo}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    motivo:
                      event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12 }}>
              <Divider />
            </Grid>

            {form.items.map(
              (item, index) => (
                <Grid size={{ xs: 12 }}
                  key={index}
                >
                  <Stack
                    direction={{
                      xs: "column",
                      md: "row",
                    }}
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
                          repuesto_id:
                            part?.id || "",
                          descripcion:
                            part?.nombre || "",
                        })
                      }
                      renderInput={(params) => (
                        <TextField
                          {...params}
                          label="Repuesto"
                        />
                      )}
                    />

                    <TextField
                      type="number"
                      label="Cantidad"
                      value={item.cantidad}
                      onChange={(event) =>
                        updateItem(index, {
                          cantidad:
                            event.target.value,
                        })
                      }
                      sx={{ width: 130 }}
                    />

                    <FormControl
                      sx={{ width: 150 }}
                    >
                      <InputLabel>
                        Urgencia
                      </InputLabel>
                      <Select
                        value={item.urgencia}
                        label="Urgencia"
                        onChange={(event) =>
                          updateItem(index, {
                            urgencia:
                              event.target.value,
                          })
                        }
                      >
                        <MenuItem value="NORMAL">
                          Normal
                        </MenuItem>
                        <MenuItem value="ALTA">
                          Alta
                        </MenuItem>
                        <MenuItem value="CRITICA">
                          Crítica
                        </MenuItem>
                      </Select>
                    </FormControl>

                    <IconButton
                      color="error"
                      disabled={
                        form.items.length === 1
                      }
                      onClick={() =>
                        setForm((current) => ({
                          ...current,
                          items:
                            current.items.filter(
                              (_, itemIndex) =>
                                itemIndex !==
                                index,
                            ),
                        }))
                      }
                    >
                      <DeleteIcon />
                    </IconButton>
                  </Stack>
                </Grid>
              ),
            )}

            <Grid size={{ xs: 12 }}>
              <Button
                startIcon={<AddIcon />}
                onClick={() =>
                  setForm((current) => ({
                    ...current,
                    items: [
                      ...current.items,
                      { ...EMPTY_ITEM },
                    ],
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
                    observaciones:
                      event.target.value,
                  }))
                }
              />
            </Grid>
          </Grid>
        </DialogContent>

        <DialogActions>
          <Button
            disabled={saving}
            onClick={() =>
              setCreateOpen(false)
            }
          >
            Cancelar
          </Button>
          <Button
            variant="contained"
            disabled={saving}
            onClick={create}
          >
            {saving
              ? "Guardando..."
              : "Crear solicitud"}
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog
        open={Boolean(detail)}
        onClose={() => setDetail(null)}
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          {detail?.numero ||
            "Detalle de solicitud"}
        </DialogTitle>

        <DialogContent>
          {detail && (
            <Stack sx={{ gap: 2, mt: 1 }}>
              <Stack
                direction="row"
                gap={1}
                flexWrap="wrap"
              >
                <Chip
                  color={statusColor(
                    detail.estado,
                  )}
                  label={detail.estado}
                />
                <Chip
                  variant="outlined"
                  label={detail.prioridad}
                />
              </Stack>

              <Typography>
                <strong>Motivo:</strong>{" "}
                {detail.motivo}
              </Typography>

              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>
                      Repuesto
                    </TableCell>
                    <TableCell align="right">
                      Cantidad
                    </TableCell>
                    <TableCell>
                      Urgencia
                    </TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {detail.items?.map(
                    (item) => (
                      <TableRow
                        key={item.id}
                      >
                        <TableCell>
                          {
                            item.repuesto
                              ?.codigo
                          }{" "}
                          ·{" "}
                          {item.descripcion}
                        </TableCell>
                        <TableCell align="right">
                          {item.cantidad}
                        </TableCell>
                        <TableCell>
                          {item.urgencia}
                        </TableCell>
                      </TableRow>
                    ),
                  )}
                </TableBody>
              </Table>

              {detail.motivo_rechazo && (
                <Alert severity="error">
                  {detail.motivo_rechazo}
                </Alert>
              )}

              {detail.orden_compra_id && (
                <Alert severity="success">
                  Orden de compra generada:
                  ID {detail.orden_compra_id}
                </Alert>
              )}
            </Stack>
          )}
        </DialogContent>

        <DialogActions>
          <Button
            onClick={() => setDetail(null)}
          >
            Cerrar
          </Button>

          {detail?.estado ===
            "BORRADOR" && (
            <Button
              variant="contained"
              startIcon={<SendIcon />}
              onClick={() =>
                runAction(
                  () =>
                    enviarSolicitudCompra(
                      detail.id,
                    ),
                  "Solicitud enviada.",
                )
              }
            >
              Solicitar
            </Button>
          )}

          {detail?.estado ===
            "SOLICITADA" && (
            <>
              <Button
                color="error"
                onClick={reject}
              >
                Rechazar
              </Button>
              <Button
                color="success"
                variant="contained"
                startIcon={<CheckIcon />}
                onClick={() =>
                  runAction(
                    () =>
                      aprobarSolicitudCompra(
                        detail.id,
                      ),
                    "Solicitud aprobada.",
                  )
                }
              >
                Aprobar
              </Button>
            </>
          )}

          {detail?.estado ===
            "APROBADA" && (
            <Button
              variant="contained"
              startIcon={
                <ShoppingCartCheckoutIcon />
              }
              onClick={() => {
                setConversion({
                  proveedor_id: "",
                  fecha_entrega_estimada:
                    "",
                  observaciones: "",
                });
                setConvertOpen(true);
              }}
            >
              Generar OC
            </Button>
          )}

          {![
            "CONVERTIDA_OC",
            "ANULADA",
          ].includes(detail?.estado) && (
            <Button
              color="error"
              variant="outlined"
              onClick={() =>
                runAction(
                  () =>
                    anularSolicitudCompra(
                      detail.id,
                    ),
                  "Solicitud anulada.",
                )
              }
            >
              Anular
            </Button>
          )}
        </DialogActions>
      </Dialog>

      <Dialog
        open={convertOpen}
        onClose={() =>
          !saving && setConvertOpen(false)
        }
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>
          Convertir en orden de compra
        </DialogTitle>

        <DialogContent>
          <Stack sx={{ gap: 2, mt: 1 }}>
            <Autocomplete
              options={suppliers}
              getOptionLabel={(supplier) =>
                `${supplier.razon_social} · ${supplier.rut}`
              }
              onChange={(_, supplier) =>
                setConversion((current) => ({
                  ...current,
                  proveedor_id:
                    supplier?.id || "",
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

            <TextField
              fullWidth
              type="date"
              label="Entrega estimada"
              InputLabelProps={{
                shrink: true,
              }}
              value={
                conversion.fecha_entrega_estimada
              }
              onChange={(event) =>
                setConversion((current) => ({
                  ...current,
                  fecha_entrega_estimada:
                    event.target.value,
                }))
              }
            />

            <TextField
              fullWidth
              multiline
              minRows={3}
              label="Observaciones de la OC"
              value={conversion.observaciones}
              onChange={(event) =>
                setConversion((current) => ({
                  ...current,
                  observaciones:
                    event.target.value,
                }))
              }
            />
          </Stack>
        </DialogContent>

        <DialogActions>
          <Button
            disabled={saving}
            onClick={() =>
              setConvertOpen(false)
            }
          >
            Cancelar
          </Button>
          <Button
            variant="contained"
            disabled={saving}
            onClick={convert}
          >
            {saving
              ? "Generando..."
              : "Generar orden"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
