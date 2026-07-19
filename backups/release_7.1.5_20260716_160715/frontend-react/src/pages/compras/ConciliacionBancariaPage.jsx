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

import BankSummaryCards from "../../components/compras/bankReconciliation/BankSummaryCards";
import BankTransactionDialog from "../../components/compras/bankReconciliation/BankTransactionDialog";
import BankTransactionTable from "../../components/compras/bankReconciliation/BankTransactionTable";
import CandidateDialog from "../../components/compras/bankReconciliation/CandidateDialog";
import {
  errorMessage,
} from "../../components/compras/bankReconciliation/utils";
import {
  conciliarMovimientoBancario,
  crearMovimientoBancario,
  desconciliarMovimientoBancario,
  obtenerCandidatosConciliacion,
  obtenerDashboardConciliacionBancaria,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
const EMPTY_FORM = {
  banco: "",
  cuenta: "",
  fecha: "",
  tipo: "EGRESO",
  monto: 0,
  descripcion: "",
  referencia: "",
  observaciones: "",
};


export default function ConciliacionBancariaPage() {
  const [data, setData] = useState(null);
  const [loading, setLoading] =
    useState(true);
  const [saving, setSaving] =
    useState(false);
  const [notice, setNotice] =
    useState(null);
  const [dialogOpen, setDialogOpen] =
    useState(false);
  const [form, setForm] = useState({
    ...EMPTY_FORM,
  });
  const [selected, setSelected] =
    useState(null);
  const [candidates, setCandidates] =
    useState([]);

  const load = useCallback(async () => {
    setLoading(true);

    try {
      setData(
        await obtenerDashboardConciliacionBancaria(),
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

  async function createTransaction() {
    if (
      !form.banco.trim() ||
      !form.cuenta.trim() ||
      !form.fecha ||
      !form.descripcion.trim() ||
      Number(form.monto) === 0
    ) {
      setNotice({
        severity: "warning",
        message:
          "Completa banco, cuenta, fecha, descripción y monto.",
      });
      return;
    }

    setSaving(true);

    try {
      await crearMovimientoBancario({
        banco: form.banco.trim(),
        cuenta: form.cuenta.trim(),
        fecha: form.fecha,
        tipo: form.tipo,
        monto: Number(form.monto),
        descripcion:
          form.descripcion.trim(),
        referencia:
          form.referencia.trim() || null,
        observaciones:
          form.observaciones.trim() || null,
      });

      setDialogOpen(false);
      setForm({ ...EMPTY_FORM });
      setNotice({
        severity: "success",
        message:
          "Movimiento bancario registrado.",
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

  async function openCandidates(row) {
    try {
      setSelected(row);
      setCandidates(
        await obtenerCandidatosConciliacion(
          row.id,
        ),
      );
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    }
  }

  async function match(candidate) {
    try {
      await conciliarMovimientoBancario(
        selected.id,
        candidate.pago_id,
      );
      setSelected(null);
      setCandidates([]);
      setNotice({
        severity: "success",
        message:
          "Movimiento conciliado correctamente.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    }
  }

  async function unmatch(row) {
    if (
      !window.confirm(
        "¿Desconciliar este movimiento?",
      )
    ) {
      return;
    }

    try {
      await desconciliarMovimientoBancario(
        row.id,
      );
      setNotice({
        severity: "success",
        message:
          "Movimiento desconciliado.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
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
            Conciliación bancaria
          </Typography>

          <Typography color="text.secondary">
            Vincula movimientos bancarios
            con pagos ejecutados.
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
            onClick={() =>
              setDialogOpen(true)
            }
          >
            Nuevo movimiento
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

      <BankSummaryCards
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
            <BankTransactionTable
              rows={
                Array.isArray(
                  data?.movimientos,
                )
                  ? data.movimientos
                  : []
              }
              onCandidates={openCandidates}
              onUnmatch={unmatch}
            />
          )}
        </CardContent>
      </Card>

      <BankTransactionDialog
        open={dialogOpen}
        saving={saving}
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
        onSave={createTransaction}
      />

      <CandidateDialog
        transaction={selected}
        candidates={candidates}
        onClose={() => {
          setSelected(null);
          setCandidates([]);
        }}
        onMatch={match}
      />
    </Box>
  );
}
