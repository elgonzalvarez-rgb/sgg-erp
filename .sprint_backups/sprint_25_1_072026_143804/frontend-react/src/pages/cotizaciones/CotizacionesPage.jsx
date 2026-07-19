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
  Typography,
} from "@mui/material";
import DescriptionIcon from "@mui/icons-material/Description";
import { useNavigate } from "react-router-dom";
import { listarCotizaciones } from "../../api/quotesApi";

function money(value) {
  return Number(value || 0).toLocaleString("es-CL", {
    style: "currency",
    currency: "CLP",
    maximumFractionDigits: 0,
  });
}

export default function CotizacionesPage() {
  const navigate = useNavigate();
  const [quotes, setQuotes] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    try {
      setQuotes(await listarCotizaciones());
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

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return (
      <Stack sx={{ minHeight: "50vh", alignItems: "center", justifyContent: "center" }}>
        <CircularProgress />
      </Stack>
    );
  }

  return (
    <Box>
      <Stack direction="row" sx={{ justifyContent: "space-between", alignItems: "center",  mb: 3 }}>
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>
            Cotizaciones
          </Typography>
          <Typography color="text.secondary">
            Presupuestos comerciales vinculados a órdenes de trabajo.
          </Typography>
        </Box>
      </Stack>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Stack sx={{ gap: 2 }}>
        {quotes.length ? quotes.map((quote) => (
          <Card key={quote.id}>
            <CardContent>
              <Stack
                direction={{ xs: "column", md: "row" }}
                gap={2}
               sx={{ justifyContent: "space-between", }}>
                <Box>
                  <Stack direction="row" gap={1} sx={{ alignItems: "center", }}>
                    <DescriptionIcon color="primary" />
                    <Typography variant="h6">{quote.numero}</Typography>
                    <Chip size="small" label={quote.estado} />
                    <Chip size="small" variant="outlined" label={`v${quote.version}`} />
                  </Stack>
                  <Typography color="text.secondary" sx={{ mt: 1 }}>
                    {quote.orden?.numero_ot} · {quote.items?.length || 0} ítem(s)
                  </Typography>
                </Box>

                <Stack direction="row" gap={2} sx={{ alignItems: "center", }}>
                  <Box sx={{ textAlign: "right" }}>
                    <Typography variant="caption" color="text.secondary">
                      Total
                    </Typography>
                    <Typography variant="h6" sx={{ fontWeight: 700 }}>
                      {money(quote.total)}
                    </Typography>
                  </Box>
                  <Button
                    variant="contained"
                    onClick={() => navigate(`/cotizaciones/${quote.id}`)}
                  >
                    Abrir
                  </Button>
                </Stack>
              </Stack>
              <Divider sx={{ mt: 2 }} />
            </CardContent>
          </Card>
        )) : (
          <Alert severity="info">
            Aún no existen cotizaciones. Créala desde el detalle de una OT con diagnóstico.
          </Alert>
        )}
      </Stack>
    </Box>
  );
}
