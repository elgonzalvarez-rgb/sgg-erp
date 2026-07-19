import { useState } from "react";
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

import InvoiceDialog from "../../components/compras/accountsPayable/InvoiceDialog";
import InvoiceTable from "../../components/compras/accountsPayable/InvoiceTable";
import PaymentDialog from "../../components/compras/accountsPayable/PaymentDialog";
import SummaryCards from "../../components/compras/accountsPayable/SummaryCards";
import useAccountsPayable, {
  EMPTY_INVOICE,
  EMPTY_PAYMENT,
} from "../../components/compras/accountsPayable/useAccountsPayable";


import "../../styles/financeVisual.css";
export default function CuentasPorPagarPage() {
  const {
    invoices,
    suppliers,
    orders,
    dashboard,
    loading,
    saving,
    notice,
    setNotice,
    load,
    createInvoice,
    registerPayment,
    cancelInvoice,
  } = useAccountsPayable();

  const [invoiceOpen, setInvoiceOpen] =
    useState(false);
  const [paymentOpen, setPaymentOpen] =
    useState(false);
  const [selected, setSelected] =
    useState(null);
  const [invoiceForm, setInvoiceForm] =
    useState({ ...EMPTY_INVOICE });
  const [paymentForm, setPaymentForm] =
    useState({ ...EMPTY_PAYMENT });

  function openInvoice() {
    setInvoiceForm({
      ...EMPTY_INVOICE,
    });
    setInvoiceOpen(true);
  }

  function openPayment(invoice) {
    setSelected(invoice);
    setPaymentForm({
      ...EMPTY_PAYMENT,
      monto: invoice.saldo,
    });
    setPaymentOpen(true);
  }

  async function saveInvoice() {
    if (
      !invoiceForm.proveedor_id ||
      !invoiceForm.folio.trim() ||
      !invoiceForm.fecha_emision ||
      !invoiceForm.fecha_vencimiento
    ) {
      setNotice({
        severity: "warning",
        message:
          "Completa proveedor, folio y fechas.",
      });
      return;
    }

    const created = await createInvoice(
      invoiceForm,
    );

    if (created) {
      setInvoiceOpen(false);
    }
  }

  async function savePayment() {
    const amount = Number(
      paymentForm.monto,
    );
    const balance = Number(
      selected?.saldo || 0,
    );

    if (
      amount <= 0 ||
      amount > balance
    ) {
      setNotice({
        severity: "warning",
        message:
          "El monto debe ser mayor que cero y no superar el saldo.",
      });
      return;
    }

    const saved = await registerPayment(
      selected,
      paymentForm,
    );

    if (saved) {
      setPaymentOpen(false);
    }
  }

  async function handleCancel(invoice) {
    const confirmed = window.confirm(
      `¿Anular la factura ${invoice.folio}?`,
    );

    if (confirmed) {
      await cancelInvoice(invoice);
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
            Cuentas por pagar
          </Typography>

          <Typography color="text.secondary">
            Facturas, vencimientos y pagos
            de proveedores.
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
            onClick={openInvoice}
          >
            Nueva factura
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

      <SummaryCards
        summary={dashboard?.resumen}
      />

      <Card>
        <CardContent>
          {loading ? (
            <Stack
              sx={{
                minHeight: 240,
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <CircularProgress />
            </Stack>
          ) : (
            <InvoiceTable
              invoices={invoices}
              onPay={openPayment}
              onCancel={handleCancel}
            />
          )}
        </CardContent>
      </Card>

      <InvoiceDialog
        open={invoiceOpen}
        saving={saving}
        form={invoiceForm}
        suppliers={suppliers}
        orders={orders}
        onClose={() =>
          setInvoiceOpen(false)
        }
        onChange={(patch) =>
          setInvoiceForm(
            (current) => ({
              ...current,
              ...patch,
            }),
          )
        }
        onSave={saveInvoice}
      />

      <PaymentDialog
        open={paymentOpen}
        saving={saving}
        invoice={selected}
        form={paymentForm}
        onClose={() =>
          setPaymentOpen(false)
        }
        onChange={(patch) =>
          setPaymentForm(
            (current) => ({
              ...current,
              ...patch,
            }),
          )
        }
        onSave={savePayment}
      />
    </Box>
  );
}
