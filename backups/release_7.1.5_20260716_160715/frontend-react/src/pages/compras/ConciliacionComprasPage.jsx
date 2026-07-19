import {
  useCallback,
  useEffect,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  Stack,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";

import MatchDetailDialog from "../../components/compras/threeWayMatch/MatchDetailDialog";
import MatchSummaryCards from "../../components/compras/threeWayMatch/MatchSummaryCards";
import MatchTable from "../../components/compras/threeWayMatch/MatchTable";
import {
  obtenerResumenConciliacionCompras,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
function errorMessage(error) {
  return (
    error?.response?.data?.error?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    "No fue posible cargar la conciliación."
  );
}


export default function ConciliacionComprasPage() {
  const [data, setData] = useState(null);
  const [selected, setSelected] =
    useState(null);
  const [loading, setLoading] =
    useState(true);
  const [error, setError] =
    useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      setData(
        await obtenerResumenConciliacionCompras(),
      );
    } catch (requestError) {
      setError(
        errorMessage(requestError),
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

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
            Conciliación de compras
          </Typography>

          <Typography color="text.secondary">
            Comparación de orden, recepción y
            factura del proveedor.
          </Typography>
        </Box>

        <Button
          variant="outlined"
          startIcon={<RefreshIcon />}
          onClick={load}
        >
          Actualizar
        </Button>
      </Stack>

      {error && (
        <Alert
          severity="error"
          sx={{ mb: 2 }}
        >
          {error}
        </Alert>
      )}

      <MatchSummaryCards
        summary={data}
      />

      <Card>
        <CardContent>
          {loading ? (
            <Stack
              sx={{
                minHeight: 260,
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <CircularProgress />
            </Stack>
          ) : (
            <MatchTable
              rows={
                Array.isArray(
                  data?.resultados,
                )
                  ? data.resultados
                  : []
              }
              onView={setSelected}
            />
          )}
        </CardContent>
      </Card>

      <MatchDetailDialog
        match={selected}
        onClose={() =>
          setSelected(null)
        }
      />
    </Box>
  );
}
