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
  Tab,
  Tabs,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import RefreshIcon from "@mui/icons-material/Refresh";

import AccountDialog from "../../components/compras/accounting/AccountDialog";
import AccountsTable from "../../components/compras/accounting/AccountsTable";
import EntriesTable from "../../components/compras/accounting/EntriesTable";
import EntryDialog from "../../components/compras/accounting/EntryDialog";
import TrialBalanceTable from "../../components/compras/accounting/TrialBalanceTable";
import {
  errorMessage,
} from "../../components/compras/accounting/utils";
import {
  anularAsiento,
  contabilizarAsiento,
  crearAsientoContable,
  crearCuentaContable,
  listarAsientosContables,
  listarCuentasContables,
  obtenerBalanceComprobacion,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
const today = new Date()
  .toISOString()
  .slice(0, 10);

const yearStart = `${new Date().getFullYear()}-01-01`;

const EMPTY_ACCOUNT = {
  codigo: "",
  nombre: "",
  tipo: "ACTIVO",
  naturaleza: "DEUDORA",
};

const EMPTY_ENTRY = {
  fecha: today,
  glosa: "",
  referencia: "",
  lineas: [
    {
      cuenta_id: "",
      descripcion: "",
      debe: 0,
      haber: 0,
      centro_costo: "",
    },
    {
      cuenta_id: "",
      descripcion: "",
      debe: 0,
      haber: 0,
      centro_costo: "",
    },
  ],
};


export default function ContabilidadGeneralPage() {
  const [tab, setTab] = useState(0);
  const [accounts, setAccounts] =
    useState([]);
  const [entries, setEntries] =
    useState([]);
  const [trialBalance, setTrialBalance] =
    useState(null);
  const [dateFrom, setDateFrom] =
    useState(yearStart);
  const [dateTo, setDateTo] =
    useState(today);
  const [loading, setLoading] =
    useState(true);
  const [saving, setSaving] =
    useState(false);
  const [notice, setNotice] =
    useState(null);
  const [accountOpen, setAccountOpen] =
    useState(false);
  const [entryOpen, setEntryOpen] =
    useState(false);
  const [accountForm, setAccountForm] =
    useState({ ...EMPTY_ACCOUNT });
  const [entryForm, setEntryForm] =
    useState({ ...EMPTY_ENTRY });

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [
        accountData,
        entryData,
        balanceData,
      ] = await Promise.all([
        listarCuentasContables(),
        listarAsientosContables(),
        obtenerBalanceComprobacion({
          date_from:
            `${dateFrom}T00:00:00`,
          date_to:
            `${dateTo}T23:59:59`,
        }),
      ]);

      setAccounts(
        Array.isArray(accountData)
          ? accountData
          : [],
      );
      setEntries(
        Array.isArray(entryData)
          ? entryData
          : [],
      );
      setTrialBalance(balanceData);
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setLoading(false);
    }
  }, [dateFrom, dateTo]);

  useEffect(() => {
    load();
  }, [load]);

  async function createAccount() {
    if (
      !accountForm.codigo.trim() ||
      !accountForm.nombre.trim()
    ) {
      setNotice({
        severity: "warning",
        message:
          "Completa código y nombre.",
      });
      return;
    }

    setSaving(true);

    try {
      await crearCuentaContable({
        codigo:
          accountForm.codigo.trim(),
        nombre:
          accountForm.nombre.trim(),
        tipo: accountForm.tipo,
        naturaleza:
          accountForm.naturaleza,
        cuenta_padre_id: null,
        permite_movimientos: true,
      });

      setAccountOpen(false);
      setAccountForm({
        ...EMPTY_ACCOUNT,
      });
      setNotice({
        severity: "success",
        message:
          "Cuenta contable creada.",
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

  async function createEntry() {
    const lines = entryForm.lineas.map(
      (line) => ({
        cuenta_id: Number(
          line.cuenta_id,
        ),
        descripcion:
          line.descripcion.trim() ||
          null,
        debe: Number(line.debe),
        haber: Number(line.haber),
        centro_costo:
          line.centro_costo.trim() ||
          null,
      }),
    );

    const totalDebit = lines.reduce(
      (total, line) =>
        total + line.debe,
      0,
    );
    const totalCredit = lines.reduce(
      (total, line) =>
        total + line.haber,
      0,
    );

    if (
      !entryForm.glosa.trim() ||
      lines.some(
        (line) => !line.cuenta_id,
      ) ||
      Math.abs(
        totalDebit - totalCredit,
      ) > 0.009 ||
      totalDebit <= 0
    ) {
      setNotice({
        severity: "warning",
        message:
          "Completa las cuentas y verifica que Debe y Haber estén cuadrados.",
      });
      return;
    }

    setSaving(true);

    try {
      await crearAsientoContable({
        fecha: entryForm.fecha,
        glosa:
          entryForm.glosa.trim(),
        referencia:
          entryForm.referencia.trim() ||
          null,
        origen: "MANUAL",
        lineas: lines,
      });

      setEntryOpen(false);
      setEntryForm({
        ...EMPTY_ENTRY,
      });
      setNotice({
        severity: "success",
        message:
          "Asiento creado en borrador.",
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
    message,
  ) {
    try {
      await action();
      setNotice({
        severity: "success",
        message,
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
            Contabilidad general
          </Typography>

          <Typography color="text.secondary">
            Plan de cuentas, asientos,
            libro diario y balance.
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

          {tab === 0 && (
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() =>
                setAccountOpen(true)
              }
            >
              Nueva cuenta
            </Button>
          )}

          {tab === 1 && (
            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() =>
                setEntryOpen(true)
              }
            >
              Nuevo asiento
            </Button>
          )}
        </Stack>
      </Stack>

      {notice && (
        <Alert
          severity={notice.severity}
          onClose={() =>
            setNotice(null)
          }
          sx={{ mb: 2 }}
        >
          {notice.message}
        </Alert>
      )}

      <Tabs
        value={tab}
        onChange={(_, value) =>
          setTab(value)
        }
        sx={{ mb: 2 }}
      >
        <Tab label="Plan de cuentas" />
        <Tab label="Libro diario" />
        <Tab label="Balance" />
      </Tabs>

      <Card>
        <CardContent>
          {tab === 2 && (
            <Stack
              direction="row"
              gap={2}
              sx={{ mb: 2 }}
            >
              <TextField
                size="small"
                type="date"
                label="Desde"
                InputLabelProps={{
                  shrink: true,
                }}
                value={dateFrom}
                onChange={(event) =>
                  setDateFrom(
                    event.target.value,
                  )
                }
              />
              <TextField
                size="small"
                type="date"
                label="Hasta"
                InputLabelProps={{
                  shrink: true,
                }}
                value={dateTo}
                onChange={(event) =>
                  setDateTo(
                    event.target.value,
                  )
                }
              />
            </Stack>
          )}

          {loading ? (
            <Stack
              sx={{
                minHeight: 280,
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <CircularProgress />
            </Stack>
          ) : tab === 0 ? (
            <AccountsTable
              rows={accounts}
            />
          ) : tab === 1 ? (
            <EntriesTable
              rows={entries}
              onPost={(entry) => {
                if (
                  window.confirm(
                    `¿Contabilizar ${entry.numero}?`,
                  )
                ) {
                  runAction(
                    () =>
                      contabilizarAsiento(
                        entry.id,
                      ),
                    "Asiento contabilizado.",
                  );
                }
              }}
              onCancel={(entry) => {
                if (
                  window.confirm(
                    `¿Anular ${entry.numero}?`,
                  )
                ) {
                  runAction(
                    () =>
                      anularAsiento(
                        entry.id,
                      ),
                    "Asiento anulado.",
                  );
                }
              }}
            />
          ) : (
            <TrialBalanceTable
              data={trialBalance}
            />
          )}
        </CardContent>
      </Card>

      <AccountDialog
        open={accountOpen}
        saving={saving}
        form={accountForm}
        onClose={() =>
          setAccountOpen(false)
        }
        onChange={(patch) =>
          setAccountForm(
            (current) => ({
              ...current,
              ...patch,
            }),
          )
        }
        onSave={createAccount}
      />

      <EntryDialog
        open={entryOpen}
        saving={saving}
        accounts={accounts.filter(
          (account) =>
            account
              .permite_movimientos,
        )}
        form={entryForm}
        onClose={() =>
          setEntryOpen(false)
        }
        onChange={(patch) =>
          setEntryForm(
            (current) => ({
              ...current,
              ...patch,
            }),
          )
        }
        onSave={createEntry}
      />
    </Box>
  );
}
