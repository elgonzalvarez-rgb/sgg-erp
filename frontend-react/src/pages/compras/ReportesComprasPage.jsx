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
  TextField,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";
import DownloadIcon from "@mui/icons-material/Download";

import LoadingPanel from "../../components/common/LoadingPanel";
import PageHeader from "../../components/common/PageHeader";
import ReportSummaryCards from "../../components/compras/monthlyReports/ReportSummaryCards";
import SupplierMonthlyTable from "../../components/compras/monthlyReports/SupplierMonthlyTable";
import {
  currentPeriod,
} from "../../components/compras/monthlyReports/utils";
import useNotice from "../../hooks/useNotice";
import {
  getApiErrorMessage,
} from "../../utils/apiErrors";
import {
  asArray,
} from "../../utils/collections";
import {
  obtenerReporteMensualCompras,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
export default function ReportesComprasPage() {
  const [period, setPeriod] =
    useState(currentPeriod());
  const [data, setData] =
    useState(null);
  const [loading, setLoading] =
    useState(true);
  const {
    notice,
    showNotice,
    clearNotice,
  } = useNotice();

  const load = useCallback(async () => {
    setLoading(true);

    try {
      setData(
        await obtenerReporteMensualCompras(
          period,
        ),
      );
    } catch (error) {
      showNotice(
        "error",
        getApiErrorMessage(
          error,
          "No fue posible cargar el reporte.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }, [period, showNotice]);

  useEffect(() => {
    load();
  }, [load]);

  function exportCsv() {
    const rows = asArray(
      data?.proveedores,
    );
    const lines = [
      [
        "Proveedor",
        "Compras",
        "Facturado",
        "Pagado",
        "Saldo",
        "Facturas",
      ],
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
            `"${String(
              value ?? "",
            ).replaceAll(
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
    const url =
      URL.createObjectURL(blob);
    const link =
      document.createElement("a");

    link.href = url;
    link.download =
      `reporte_compras_${period}.csv`;
    link.click();
    URL.revokeObjectURL(url);
  }

  const actions = (
    <>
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
    </>
  );

  return (
    <Box className="sgg-finance-page">
      <PageHeader
        title="Reportes de compras"
        subtitle={
          "Consolidado mensual de compras, facturas, pagos y saldos."
        }
        actions={actions}
      />

      {notice && (
        <Alert
          severity={notice.severity}
          onClose={clearNotice}
          sx={{ mb: 2 }}
        >
          {notice.message}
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
            <LoadingPanel
              minHeight={260}
            />
          ) : (
            <SupplierMonthlyTable
              rows={asArray(
                data?.proveedores,
              )}
            />
          )}
        </CardContent>
      </Card>
    </Box>
  );
}
