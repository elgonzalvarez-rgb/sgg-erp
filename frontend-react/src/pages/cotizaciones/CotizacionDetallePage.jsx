import { useCallback, useEffect, useState } from "react";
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
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import ArrowBackIcon from "@mui/icons-material/ArrowBack";
import CheckIcon from "@mui/icons-material/Check";
import ContentCopyIcon from "@mui/icons-material/ContentCopy";
import DeleteIcon from "@mui/icons-material/Delete";
import HistoryIcon from "@mui/icons-material/History";
import PictureAsPdfIcon from "@mui/icons-material/PictureAsPdf";
import SendIcon from "@mui/icons-material/Send";
import { useNavigate, useParams } from "react-router-dom";

import {
  actualizarCotizacion,
  aprobarCotizacion,
  descargarPdfCotizacion,
  duplicarCotizacion,
  enviarCotizacion,
  obtenerCotizacion,
  obtenerHistorialCotizacion,
  rechazarCotizacion,
} from "../../api/quotesApi";
import { getApiErrorMessage } from "../../api/api";

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

function formatDate(value) {
  if (!value) return "-";
  return new Date(value).toLocaleString("es-CL");
}

export default function CotizacionDetallePage() {
  const { id } = useParams();
  const navigate = useNavigate();

  const [quote, setQuote] = useState(null);
  const [history, setHistory] = useState([]);
  const [items, setItems] = useState([]);
  const [discount, setDiscount] = useState(0);
  const [observations, setObservations] = useState("");
  const [saving, setSaving] = useState(false);
  const [rejectOpen, setRejectOpen] = useState(false);
  const [rejectReason, setRejectReason] = useState("");
  const [notice, setNotice] = useState(null);

  const load = useCallback(async () => {
    try {
      const [quoteData, historyData] = await Promise.all([
        obtenerCotizacion(id),
        obtenerHistorialCotizacion(id),
      ]);

      setQuote(quoteData);
      setHistory(historyData || []);
      setItems(quoteData.items || []);
      setDiscount(quoteData.descuento || 0);
      setObservations(quoteData.observaciones || "");
    } catch (error) {
      setNotice({
        severity: "error",
        message: getApiErrorMessage(
          error,
          "No fue posible cargar la cotización.",
        ),
      });
    }
  }, [id]);

  useEffect(() => {
    load();
  }, [load]);

  async function execute(fn, message) {
    setSaving(true);

    try {
      const updated = await fn();

      setQuote(updated);
      setItems(updated.items || []);
      setDiscount(updated.descuento || 0);
      setObservations(updated.observaciones || "");
      setNotice({ severity: "success", message });

      const historyData = await obtenerHistorialCotizacion(updated.id);
      setHistory(historyData || []);

      return updated;
    } catch (error) {
      setNotice({
        severity: "error",
        message: getApiErrorMessage(error),
      });
      return null;
    } finally {
      setSaving(false);
    }
  }

  function updateItem(index, field, value) {
    setItems((current) =>
      current.map((item, itemIndex) =>
        itemIndex === index
          ? { ...item, [field]: value }
          : item,
      ),
    );
  }

  function addItem() {
    setItems((current) => [
      ...current,
      {
        tipo: "SERVICIO",
        descripcion: "",
        cantidad: 1,
        precio_unitario: 0,
        descuento: 0,
      },
    ]);
  }

  async function downloadPdf() {
    setSaving(true);

    try {
      await descargarPdfCotizacion(
        id,
        `${quote.numero}_v${quote.version}`,
      );
      setNotice({
        severity: "success",
        message: "PDF generado correctamente.",
      });

      const historyData = await obtenerHistorialCotizacion(id);
      setHistory(historyData || []);
    } catch (error) {
      setNotice({
        severity: "error",
        message: getApiErrorMessage(
          error,
          "No fue posible generar el PDF.",
        ),
      });
    } finally {
      setSaving(false);
    }
  }

  async function duplicate() {
    const created = await execute(
      () => duplicarCotizacion(id),
      "Nueva versión creada correctamente.",
    );

    if (created) {
      navigate(`/cotizaciones/${created.id}`);
    }
  }

  if (!quote && !notice) {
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

  if (!quote) {
    return <Alert severity={notice.severity}>{notice.message}</Alert>;
  }

  const editable = quote.estado === "BORRADOR";

  return (
    <Box>
      <Button
        startIcon={<ArrowBackIcon />}
        onClick={() => navigate("/cotizaciones")}
        sx={{ mb: 2 }}
      >
        Volver
      </Button>

      {notice && (
        <Alert severity={notice.severity} sx={{ mb: 2 }}>
          {notice.message}
        </Alert>
      )}

      <Stack
        direction={{ xs: "column", md: "row" }}
        gap={2}
        sx={{ justifyContent: "space-between",  mb: 3 }}
      >
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>
            {quote.numero}
          </Typography>
          <Typography color="text.secondary">
            {quote.orden?.numero_ot} · Versión {quote.version}
          </Typography>
        </Box>

        <Stack direction="row" gap={1} sx={{ flexWrap: "wrap", }}>
          <Chip
            label={quote.estado}
            color={quote.estado === "APROBADA" ? "success" : "default"}
          />

          <Button
            variant="outlined"
            startIcon={<PictureAsPdfIcon />}
            disabled={saving}
            onClick={downloadPdf}
          >
            Descargar PDF
          </Button>

          <Button
            variant="outlined"
            startIcon={<ContentCopyIcon />}
            disabled={saving}
            onClick={duplicate}
          >
            Nueva versión
          </Button>

          {editable && (
            <Button
              startIcon={<SendIcon />}
              variant="contained"
              disabled={saving || !items.length}
              onClick={() =>
                execute(
                  () => enviarCotizacion(id),
                  "Cotización enviada.",
                )
              }
            >
              Enviar
            </Button>
          )}

          {quote.estado === "ENVIADA" && (
            <>
              <Button
                startIcon={<CheckIcon />}
                color="success"
                variant="contained"
                disabled={saving}
                onClick={() =>
                  execute(
                    () => aprobarCotizacion(id),
                    "Cotización aprobada.",
                  )
                }
              >
                Aprobar
              </Button>

              <Button
                color="error"
                variant="outlined"
                onClick={() => setRejectOpen(true)}
              >
                Rechazar
              </Button>
            </>
          )}
        </Stack>
      </Stack>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: { xs: "1fr", xl: "2fr 1fr" },
          gap: 2,
        }}
      >
        <Stack gap={2}>
          <Card>
            <CardContent>
              <Stack
                direction="row"
               sx={{ justifyContent: "space-between", alignItems: "center", }}>
                <Typography variant="h6">Ítems</Typography>

                <Button
                  disabled={!editable}
                  startIcon={<AddIcon />}
                  onClick={addItem}
                >
                  Agregar
                </Button>
              </Stack>

              <Divider sx={{ my: 2 }} />

              <Stack sx={{ gap: 2 }}>
                {items.map((item, index) => (
                  <Stack
                    key={`${item.id || "new"}-${index}`}
                    direction={{ xs: "column", md: "row" }}
                    gap={1}
                   sx={{ alignItems: { md: "center" }, }}>
                    <TextField
                      disabled={!editable}
                      label="Descripción"
                      value={item.descripcion}
                      onChange={(event) =>
                        updateItem(
                          index,
                          "descripcion",
                          event.target.value,
                        )
                      }
                      sx={{ flex: 1 }}
                    />

                    <TextField
                      disabled={!editable}
                      type="number"
                      label="Cantidad"
                      value={item.cantidad}
                      onChange={(event) =>
                        updateItem(
                          index,
                          "cantidad",
                          Number(event.target.value),
                        )
                      }
                      sx={{ width: 130 }}
                    />

                    <TextField
                      disabled={!editable}
                      type="number"
                      label="Precio"
                      value={item.precio_unitario}
                      onChange={(event) =>
                        updateItem(
                          index,
                          "precio_unitario",
                          Number(event.target.value),
                        )
                      }
                      sx={{ width: 160 }}
                    />

                    <Button
                      disabled={!editable}
                      color="error"
                      startIcon={<DeleteIcon />}
                      onClick={() =>
                        setItems((current) =>
                          current.filter((_, i) => i !== index),
                        )
                      }
                    >
                      Quitar
                    </Button>
                  </Stack>
                ))}
              </Stack>

              <TextField
                disabled={!editable}
                fullWidth
                multiline
                minRows={3}
                label="Observaciones comerciales"
                value={observations}
                onChange={(event) =>
                  setObservations(event.target.value)
                }
                sx={{ mt: 3 }}
              />

              {editable && (
                <Button
                  variant="contained"
                  disabled={saving}
                  sx={{ mt: 2 }}
                  onClick={() =>
                    execute(
                      () =>
                        actualizarCotizacion(id, {
                          observaciones: observations || null,
                          descuento: Number(discount || 0),
                          items: items.map((item) => ({
                            tipo: item.tipo,
                            descripcion: item.descripcion,
                            cantidad: Number(item.cantidad),
                            precio_unitario: Number(
                              item.precio_unitario,
                            ),
                            descuento: Number(item.descuento || 0),
                          })),
                        }),
                      "Cotización guardada.",
                    )
                  }
                >
                  Guardar cambios
                </Button>
              )}
            </CardContent>
          </Card>
        </Stack>

        <Stack gap={2}>
          <Card>
            <CardContent>
              <Typography variant="h6">Resumen</Typography>
              <Divider sx={{ my: 2 }} />

              <Stack sx={{ gap: 1.5 }}>
                <Stack direction="row" sx={{ justifyContent: "space-between", }}>
                  <Typography>Subtotal</Typography>
                  <Typography>{money(quote.subtotal)}</Typography>
                </Stack>

                <TextField
                  disabled={!editable}
                  type="number"
                  label="Descuento"
                  value={discount}
                  onChange={(event) =>
                    setDiscount(event.target.value)
                  }
                />

                <Stack direction="row" sx={{ justifyContent: "space-between", }}>
                  <Typography>IVA</Typography>
                  <Typography>{money(quote.iva)}</Typography>
                </Stack>

                <Divider />

                <Stack direction="row" sx={{ justifyContent: "space-between", }}>
                  <Typography variant="h6">Total</Typography>
                  <Typography variant="h6">
                    {money(quote.total)}
                  </Typography>
                </Stack>
              </Stack>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Stack direction="row" gap={1} sx={{ alignItems: "center", }}>
                <HistoryIcon color="primary" />
                <Typography variant="h6">Historial comercial</Typography>
              </Stack>

              <Divider sx={{ my: 2 }} />

              <Stack gap={1.5}>
                {history.length ? (
                  history.map((event) => (
                    <Box key={event.id}>
                      <Typography sx={{ fontWeight: 600 }}>
                        {event.accion.replaceAll("_", " ")}
                      </Typography>
                      <Typography variant="body2">
                        {event.comentario || "Sin comentario"}
                      </Typography>
                      <Typography
                        variant="caption"
                        color="text.secondary"
                      >
                        {formatDate(event.fecha)}
                        {event.usuario ? ` · ${event.usuario}` : ""}
                      </Typography>
                    </Box>
                  ))
                ) : (
                  <Alert severity="info">
                    Aún no hay eventos registrados.
                  </Alert>
                )}
              </Stack>
            </CardContent>
          </Card>
        </Stack>
      </Box>

      <Dialog
        open={rejectOpen}
        onClose={() => setRejectOpen(false)}
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>Rechazar cotización</DialogTitle>

        <DialogContent>
          <TextField
            fullWidth
            multiline
            minRows={4}
            label="Motivo"
            value={rejectReason}
            onChange={(event) =>
              setRejectReason(event.target.value)
            }
            sx={{ mt: 1 }}
          />
        </DialogContent>

        <DialogActions>
          <Button onClick={() => setRejectOpen(false)}>
            Cancelar
          </Button>

          <Button
            color="error"
            variant="contained"
            disabled={saving || rejectReason.trim().length < 5}
            onClick={async () => {
              const updated = await execute(
                () => rechazarCotizacion(id, rejectReason.trim()),
                "Cotización rechazada.",
              );

              if (updated) {
                setRejectOpen(false);
              }
            }}
          >
            Rechazar
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
