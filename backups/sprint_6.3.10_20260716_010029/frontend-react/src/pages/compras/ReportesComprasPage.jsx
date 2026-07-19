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
  TextField,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import DownloadIcon from "@mui/icons-material/Download";

import ReportSummaryCards from "../../components/compras/monthlyReports/ReportSummaryCards";
import SupplierMonthlyTable from "../../components/compras/monthlyReports/SupplierMonthlyTable";
import {
  currentPeriod,
  errorMessage,
} from "../../components/compras/monthlyReports/utils";
import {
  obtenerReporteMensualCompras,
} from "../../services/purchasingApi";


export default function ReportesComprasPage() {
  const [period, setPeriod] = useState(
    currentPeriod(),
  );
  const [data, setData] = useState(null);
  const [loading, setLoading] =
    useState(true);
  const [error, setError] =
    useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      setData(
        await obtenerReporteMensualCompras(
          period,
        ),
      );
    } catch (requestError) {
      setError(
        errorMessage(requestError),
      );
    } finally {
      setLoading(false);
    }
  }, [period]);

  useEffect(() => {
    load();
  }, [load]);

  function exportCsv() {
    const rows = Array.isArray(
      data?.proveedores,
    )
      ? data.proveedores
      : [];

    const header = [
      "Proveedor",
      "Compras",
      "Facturado",
      "Pagado",
      "Saldo",
      "Facturas",
    ];

    const lines = [
      header,
      ...rows.map((row) => [
        row.proveedor,
        row.compras,
        row.facturado,
        row.pagado,
        row.saldo,
        row.facturas,
      ]),
    ];

    const content = lines
      .map((line) =>
        line
          .map((value) =>
            `"${String(value ?? "").replaceAll(
              '"',
              '""',
            )}"`,
          )
          .join(";"),
      )
      .join("\n");

    const blob = new Blob(
      [content],
      {
        type:
          "text/csv;charset=utf-8;",
      },
    );
    const url = URL.createObjectURL(blob);
    const link =
      document.createElement("a");

    link.href = url;
    link.download =
      `reporte_compras_${period}.csv`;
    link.click();

    URL.revokeObjectURL(url);
  }

  return (
    <Box>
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
            Reportes de compras
          </Typography>

          <Typography color="text.secondary">
            Consolidado mensual de compras,
            facturas, pagos y saldos.
          </Typography>
        </Box>

        <Stack direction="row" gap={1}>
          <TextField
            size="small"
            type="month"
            label="Período"
            InputLabelProps={{
              shrink: true,
            }}
            value={period}
            onChange={(event) =>
              setPeriod(
                event.target.value,
              )
            }
          />

          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={load}
          >
            Actualizar
          </Button>

          <Button
            variant="contained"
            startIcon={<DownloadIcon />}
            onClick={exportCsv}
            disabled={!data}
          >
            Exportar CSV
          </Button>
        </Stack>
      </Stack>

      {error && (
        <Alert
          severity="error"
          sx={{ mb: 2 }}
        >
          {error}
        </Alert>
      )}

      <ReportSummaryCards
        summary={data?.resumen}
      />

      <Card>
        <CardContent>
          <Typography
            variant="h6"
            sx={{ mb: 2 }}
          >
            Resumen por proveedor
          </Typography>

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
            <SupplierMonthlyTable
              rows={
                Array.isArray(
                  data?.proveedores,
                )
                  ? data.proveedores
                  : []
              }
            />
          )}
        </CardContent>
      </Card>
    </Box>
  );
}
