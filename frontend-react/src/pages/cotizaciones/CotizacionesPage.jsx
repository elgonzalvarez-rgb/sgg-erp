import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  InputAdornment,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import DescriptionIcon from "@mui/icons-material/Description";
import RefreshIcon from "@mui/icons-material/Refresh";
import SearchIcon from "@mui/icons-material/Search";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import { useNavigate } from "react-router-dom";
import {
  listarCotizaciones,
  obtenerResumenCotizaciones,
} from "../../api/quotesApi";

const STATUSES = ["TODAS", "BORRADOR", "ENVIADA", "APROBADA", "RECHAZADA"];

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

function statusColor(status) {
  if (status === "APROBADA") return "success";
  if (status === "RECHAZADA") return "error";
  if (status === "ENVIADA") return "warning";
  return "default";
}

function KpiCard({ label, value, helper, icon }) {
  return (
    <Card variant="outlined">
      <CardContent>
        <Stack direction="row" spacing={1.5} alignItems="center">
          <Box sx={{ color: "primary.main", display: "flex" }}>{icon}</Box>
          <Box>
            <Typography variant="caption" color="text.secondary">{label}</Typography>
            <Typography variant="h5" sx={{ fontWeight: 800 }}>{value}</Typography>
            <Typography variant="caption" color="text.secondary">{helper}</Typography>
          </Box>
        </Stack>
      </CardContent>
    </Card>
  );
}

export default function CotizacionesPage() {
  const navigate = useNavigate();
  const [quotes, setQuotes] = useState([]);
  const [summary, setSummary] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");
  const [search, setSearch] = useState("");
  const [status, setStatus] = useState("TODAS");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const [quoteData, summaryData] = await Promise.all([
        listarCotizaciones(),
        obtenerResumenCotizaciones(),
      ]);
      setQuotes(quoteData || []);
      setSummary(summaryData || null);
      setError("");
    } catch (requestError) {
      setError(
        requestError?.response?.data?.error?.message
        || "No fue posible cargar las cotizaciones.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const filtered = useMemo(() => {
    const term = search.trim().toLowerCase();
    return quotes.filter((quote) => {
      const matchesStatus = status === "TODAS" || quote.estado === status;
      const haystack = [
        quote.numero,
        quote.orden?.numero_ot,
        quote.orden?.diagnostico,
      ].filter(Boolean).join(" ").toLowerCase();
      return matchesStatus && (!term || haystack.includes(term));
    });
  }, [quotes, search, status]);

  if (loading) {
    return (
      <Stack sx={{ minHeight: "50vh", alignItems: "center", justifyContent: "center" }}>
        <CircularProgress />
      </Stack>
    );
  }

  return (
    <Box>
      <Stack direction={{ xs: "column", md: "row" }} gap={2} sx={{ justifyContent: "space-between", alignItems: { md: "center" }, mb: 3 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 800 }}>Cotizaciones</Typography>
          <Typography color="text.secondary">
            Control comercial, seguimiento y aprobación de presupuestos del taller.
          </Typography>
        </Box>
        <Button startIcon={<RefreshIcon />} variant="outlined" onClick={load}>Actualizar</Button>
      </Stack>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(2, 1fr)", xl: "repeat(4, 1fr)" }, gap: 2, mb: 3 }}>
        <KpiCard label="Monto aprobado" value={money(summary?.monto_aprobado)} helper={`${summary?.cantidad_aprobada || 0} aprobadas`} icon={<TrendingUpIcon />} />
        <KpiCard label="Pendiente de respuesta" value={money(summary?.monto_pendiente)} helper={`${summary?.cantidad_enviada || 0} enviadas`} icon={<DescriptionIcon />} />
        <KpiCard label="Conversión" value={`${summary?.conversion || 0}%`} helper="Aprobadas sobre decisiones" icon={<TrendingUpIcon />} />
        <KpiCard label="Total gestionado" value={money(summary?.monto_total)} helper={`${summary?.cantidad_total || 0} cotizaciones`} icon={<DescriptionIcon />} />
      </Box>

      <Card variant="outlined" sx={{ mb: 2 }}>
        <CardContent>
          <Stack direction={{ xs: "column", md: "row" }} spacing={2}>
            <TextField
              fullWidth
              label="Buscar por cotización, OT o diagnóstico"
              value={search}
              onChange={(event) => setSearch(event.target.value)}
              InputProps={{ startAdornment: <InputAdornment position="start"><SearchIcon /></InputAdornment> }}
            />
            <TextField select label="Estado" value={status} onChange={(event) => setStatus(event.target.value)} sx={{ minWidth: 190 }}>
              {STATUSES.map((item) => <MenuItem key={item} value={item}>{item}</MenuItem>)}
            </TextField>
          </Stack>
        </CardContent>
      </Card>

      <Stack sx={{ gap: 2 }}>
        {filtered.length ? filtered.map((quote) => (
          <Card key={quote.id} variant="outlined">
            <CardContent>
              <Stack direction={{ xs: "column", md: "row" }} gap={2} sx={{ justifyContent: "space-between", alignItems: { md: "center" } }}>
                <Box>
                  <Stack direction="row" gap={1} sx={{ alignItems: "center", flexWrap: "wrap" }}>
                    <DescriptionIcon color="primary" />
                    <Typography variant="h6" sx={{ fontWeight: 750 }}>{quote.numero}</Typography>
                    <Chip size="small" color={statusColor(quote.estado)} label={quote.estado} />
                    <Chip size="small" variant="outlined" label={`v${quote.version}`} />
                  </Stack>
                  <Typography color="text.secondary" sx={{ mt: 1 }}>
                    {quote.orden?.numero_ot} · {quote.items?.length || 0} ítem(s)
                  </Typography>
                  {quote.orden?.diagnostico && (
                    <Typography variant="body2" sx={{ mt: 0.5 }} noWrap>{quote.orden.diagnostico}</Typography>
                  )}
                </Box>
                <Stack direction="row" gap={2} sx={{ alignItems: "center", justifyContent: "space-between" }}>
                  <Box sx={{ textAlign: "right" }}>
                    <Typography variant="caption" color="text.secondary">Total</Typography>
                    <Typography variant="h6" sx={{ fontWeight: 800 }}>{money(quote.total)}</Typography>
                  </Box>
                  <Button variant="contained" onClick={() => navigate(`/cotizaciones/${quote.id}`)}>Abrir</Button>
                </Stack>
              </Stack>
            </CardContent>
          </Card>
        )) : (
          <Alert severity="info">No hay cotizaciones para los filtros seleccionados.</Alert>
        )}
      </Stack>
    </Box>
  );
}
