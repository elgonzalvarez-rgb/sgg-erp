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
import AddIcon from "@mui/icons-material/Add";
import RefreshIcon from "@mui/icons-material/Refresh";

import ScheduleDialog from "../../components/compras/paymentSchedules/ScheduleDialog";
import ScheduleSummaryCards from "../../components/compras/paymentSchedules/ScheduleSummaryCards";
import ScheduleTable from "../../components/compras/paymentSchedules/ScheduleTable";
import {
  errorMessage,
} from "../../components/compras/paymentSchedules/utils";
import {
  anularProgramacionPago,
  aprobarProgramacionPago,
  crearProgramacionPago,
  ejecutarProgramacionPago,
  listarFacturasProveedor,
  obtenerDashboardProgramacionesPago,
  rechazarProgramacionPago,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
const EMPTY_FORM = {
  factura_id: "",
  fecha_programada: "",
  monto_programado: 0,
  medio_pago: "TRANSFERENCIA",
  banco: "",
  cuenta_destino: "",
  referencia: "",
  observaciones: "",
};


export default function ProgramacionPagosPage() {
  const [data, setData] = useState(null);
  const [invoices, setInvoices] =
    useState([]);
  const [loading, setLoading] =
    useState(true);
  const [saving, setSaving] =
    useState(false);
  const [dialogOpen, setDialogOpen] =
    useState(false);
  const [form, setForm] = useState({
    ...EMPTY_FORM,
  });
  const [notice, setNotice] =
    useState(null);

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [
        dashboardData,
        invoiceData,
      ] = await Promise.all([
        obtenerDashboardProgramacionesPago(),
        listarFacturasProveedor(),
      ]);

      setData(dashboardData);
      setInvoices(
        Array.isArray(invoiceData)
          ? invoiceData.filter(
              (invoice) =>
                ![
                  "PAGADA",
                  "ANULADA",
                ].includes(
                  invoice.estado,
                ) &&
                Number(invoice.saldo) > 0,
            )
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

  function openDialog() {
    setForm({ ...EMPTY_FORM });
    setDialogOpen(true);
  }

  async function createSchedule() {
    if (
      !form.factura_id ||
      !form.fecha_programada ||
      Number(
        form.monto_programado,
      ) <= 0
    ) {
      setNotice({
        severity: "warning",
        message:
          "Completa factura, fecha y monto.",
      });
      return;
    }

    setSaving(true);

    try {
      await crearProgramacionPago({
        factura_id: Number(
          form.factura_id,
        ),
        fecha_programada:
          form.fecha_programada,
        monto_programado: Number(
          form.monto_programado,
        ),
        medio_pago: form.medio_pago,
        banco:
          form.banco.trim() || null,
        cuenta_destino:
          form.cuenta_destino.trim() ||
          null,
        referencia:
          form.referencia.trim() ||
          null,
        observaciones:
          form.observaciones.trim() ||
          null,
      });

      setDialogOpen(false);
      setNotice({
        severity: "success",
        message:
          "Pago enviado a aprobación.",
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
      await action();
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

  function reject(row) {
    const reason = window.prompt(
      "Motivo del rechazo:",
    );

    if (
      !reason ||
      reason.trim().length < 5
    ) {
      return;
    }

    runAction(
      () =>
        rechazarProgramacionPago(
          row.id,
          reason.trim(),
        ),
      "Programación rechazada.",
    );
  }

  function confirmAction(
    message,
    action,
    successMessage,
  ) {
    if (window.confirm(message)) {
      runAction(
        action,
        successMessage,
      );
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
            Programación de pagos
          </Typography>

          <Typography color="text.secondary">
            Solicitud, aprobación y ejecución
            controlada de pagos.
          </Typography>
        </Box>

        <Stack direction="row" gap={1}>
          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={load}
          >
            Actualizar
          </Button>

          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={openDialog}
          >
            Programar pago
          </Button>
        </Stack>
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

      <ScheduleSummaryCards
        summary={data?.resumen}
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
            <ScheduleTable
              rows={
                Array.isArray(
                  data?.programaciones,
                )
                  ? data.programaciones
                  : []
              }
              onApprove={(row) =>
                confirmAction(
                  `¿Aprobar ${row.numero}?`,
                  () =>
                    aprobarProgramacionPago(
                      row.id,
                    ),
                  "Pago aprobado.",
                )
              }
              onReject={reject}
              onExecute={(row) =>
                confirmAction(
                  `¿Ejecutar el pago ${row.numero}?`,
                  () =>
                    ejecutarProgramacionPago(
                      row.id,
                    ),
                  "Pago ejecutado y registrado.",
                )
              }
              onCancel={(row) =>
                confirmAction(
                  `¿Anular ${row.numero}?`,
                  () =>
                    anularProgramacionPago(
                      row.id,
                    ),
                  "Programación anulada.",
                )
              }
            />
          )}
        </CardContent>
      </Card>

      <ScheduleDialog
        open={dialogOpen}
        saving={saving}
        invoices={invoices}
        form={form}
        onClose={() =>
          setDialogOpen(false)
        }
        onChange={(patch) =>
          setForm((current) => ({
            ...current,
            ...patch,
          }))
        }
        onSave={createSchedule}
      />
    </Box>
  );
}
