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
import DeleteIcon from "@mui/icons-material/Delete";
import SendIcon from "@mui/icons-material/Send";
import { useNavigate, useParams } from "react-router-dom";
import {
  actualizarCotizacion,
  aprobarCotizacion,
  enviarCotizacion,
  obtenerCotizacion,
  rechazarCotizacion,
} from "../../api/quotesApi";

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

export default function CotizacionDetallePage() {
  const { id } = useParams();
  const navigate = useNavigate();
  const [quote, setQuote] = useState(null);
  const [items, setItems] = useState([]);
  const [discount, setDiscount] = useState(0);
  const [observations, setObservations] = useState("");
  const [saving, setSaving] = useState(false);
  const [rejectOpen, setRejectOpen] = useState(false);
  const [rejectReason, setRejectReason] = useState("");
  const [notice, setNotice] = useState("");

  const load = useCallback(async () => {
    const data = await obtenerCotizacion(id);
    setQuote(data);
    setItems(data.items || []);
    setDiscount(data.descuento || 0);
    setObservations(data.observaciones || "");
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
      setNotice(message);
      return true;
    } finally {
      setSaving(false);
    }
  }

  function updateItem(index, field, value) {
    setItems((current) => current.map((item, itemIndex) => (
      itemIndex === index ? { ...item, [field]: value } : item
    )));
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

  if (!quote) {
    return (
      <Stack sx={{ minHeight: "50vh", alignItems: "center", justifyContent: "center" }}>
        <CircularProgress />
      </Stack>
    );
  }

  const editable = quote.estado === "BORRADOR";

  return (
    <Box>
      <Button startIcon={<ArrowBackIcon />} onClick={() => navigate("/cotizaciones")} sx={{ mb: 2 }}>
        Volver
      </Button>

      {notice && <Alert severity="success" sx={{ mb: 2 }}>{notice}</Alert>}

      <Stack direction={{ xs: "column", md: "row" }} justifyContent="space-between" gap={2} sx={{ mb: 3 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>{quote.numero}</Typography>
          <Typography color="text.secondary">
            {quote.orden?.numero_ot} · Versión {quote.version}
          </Typography>
        </Box>
        <Stack direction="row" gap={1} flexWrap="wrap">
          <Chip label={quote.estado} color={quote.estado === "APROBADA" ? "success" : "default"} />
          {editable && (
            <Button
              startIcon={<SendIcon />}
              variant="contained"
              disabled={saving || !items.length}
              onClick={() => execute(() => enviarCotizacion(id), "Cotización enviada.")}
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
                onClick={() => execute(() => aprobarCotizacion(id), "Cotización aprobada.")}
              >
                Aprobar
              </Button>
              <Button color="error" variant="outlined" onClick={() => setRejectOpen(true)}>
                Rechazar
              </Button>
            </>
          )}
        </Stack>
      </Stack>

      <Stack sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", xl: "2fr 1fr" }, gap: 2 }}>
        <Card>
          <CardContent>
            <Stack direction="row" justifyContent="space-between" alignItems="center">
              <Typography variant="h6">Ítems</Typography>
              <Button disabled={!editable} startIcon={<AddIcon />} onClick={addItem}>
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
                  alignItems={{ md: "center" }}
                >
                  <TextField
                    disabled={!editable}
                    label="Descripción"
                    value={item.descripcion}
                    onChange={(event) => updateItem(index, "descripcion", event.target.value)}
                    sx={{ flex: 1 }}
                  />
                  <TextField
                    disabled={!editable}
                    type="number"
                    label="Cantidad"
                    value={item.cantidad}
                    onChange={(event) => updateItem(index, "cantidad", Number(event.target.value))}
                    sx={{ width: 130 }}
                  />
                  <TextField
                    disabled={!editable}
                    type="number"
                    label="Precio"
                    value={item.precio_unitario}
                    onChange={(event) => updateItem(index, "precio_unitario", Number(event.target.value))}
                    sx={{ width: 160 }}
                  />
                  <Button
                    disabled={!editable}
                    color="error"
                    startIcon={<DeleteIcon />}
                    onClick={() => setItems((current) => current.filter((_, i) => i !== index))}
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
              onChange={(event) => setObservations(event.target.value)}
              sx={{ mt: 3 }}
            />

            {editable && (
              <Button
                variant="contained"
                disabled={saving}
                sx={{ mt: 2 }}
                onClick={() => execute(
                  () => actualizarCotizacion(id, {
                    observaciones: observations || null,
                    descuento: Number(discount || 0),
                    items: items.map((item) => ({
                      tipo: item.tipo,
                      descripcion: item.descripcion,
                      cantidad: Number(item.cantidad),
                      precio_unitario: Number(item.precio_unitario),
                      descuento: Number(item.descuento || 0),
                    })),
                  }),
                  "Cotización guardada.",
                )}
              >
                Guardar cambios
              </Button>
            )}
          </CardContent>
        </Card>

        <Card>
          <CardContent>
            <Typography variant="h6">Resumen</Typography>
            <Divider sx={{ my: 2 }} />
            <Stack sx={{ gap: 1.5 }}>
              <Stack direction="row" justifyContent="space-between">
                <Typography>Subtotal</Typography>
                <Typography>{money(quote.subtotal)}</Typography>
              </Stack>
              <TextField
                disabled={!editable}
                type="number"
                label="Descuento"
                value={discount}
                onChange={(event) => setDiscount(event.target.value)}
              />
              <Stack direction="row" justifyContent="space-between">
                <Typography>IVA</Typography>
                <Typography>{money(quote.iva)}</Typography>
              </Stack>
              <Divider />
              <Stack direction="row" justifyContent="space-between">
                <Typography variant="h6">Total</Typography>
                <Typography variant="h6">{money(quote.total)}</Typography>
              </Stack>
            </Stack>
          </CardContent>
        </Card>
      </Stack>

      <Dialog open={rejectOpen} onClose={() => setRejectOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>Rechazar cotización</DialogTitle>
        <DialogContent>
          <TextField
            fullWidth
            multiline
            minRows={4}
            label="Motivo"
            value={rejectReason}
            onChange={(event) => setRejectReason(event.target.value)}
            sx={{ mt: 1 }}
          />
        </DialogContent>
        <DialogActions>
          <Button onClick={() => setRejectOpen(false)}>Cancelar</Button>
          <Button
            color="error"
            variant="contained"
            disabled={saving || rejectReason.trim().length < 5}
            onClick={async () => {
              const ok = await execute(
                () => rechazarCotizacion(id, rejectReason.trim()),
                "Cotización rechazada.",
              );
              if (ok) setRejectOpen(false);
            }}
          >
            Rechazar
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
