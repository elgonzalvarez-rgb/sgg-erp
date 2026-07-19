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
import AddIcon from "@mui/icons-material/Add";
import RefreshIcon from "@mui/icons-material/Refresh";

import LoadingPanel from "../../components/common/LoadingPanel";
import PageHeader from "../../components/common/PageHeader";
import BudgetControlTable from "../../components/compras/budgets/BudgetControlTable";
import BudgetDialog from "../../components/compras/budgets/BudgetDialog";
import BudgetSummaryCards from "../../components/compras/budgets/BudgetSummaryCards";
import {
  currentYearMonth,
} from "../../components/compras/budgets/utils";
import useNotice from "../../hooks/useNotice";
import {
  getApiErrorMessage,
} from "../../utils/apiErrors";
import {
  asArray,
} from "../../utils/collections";
import {
  crearPresupuestoCompra,
  listarProveedores,
  obtenerControlPresupuestario,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
const current = currentYearMonth();

const EMPTY_FORM = {
  nombre: "",
  anio: current.year,
  mes: current.month,
  proveedor_id: "",
  centro_costo: "",
  categoria: "",
  monto_presupuestado: 0,
  umbral_alerta: 90,
  observaciones: "",
};


export default function PresupuestoComprasPage() {
  const [year, setYear] =
    useState(current.year);
  const [month, setMonth] =
    useState(current.month);
  const [data, setData] =
    useState(null);
  const [suppliers, setSuppliers] =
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
  const {
    notice,
    showNotice,
    clearNotice,
  } = useNotice();

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [
        dashboardData,
        supplierData,
      ] = await Promise.all([
        obtenerControlPresupuestario({
          year,
          month,
        }),
        listarProveedores({
          active_only: true,
        }),
      ]);

      setData(dashboardData);
      setSuppliers(
        asArray(supplierData),
      );
    } catch (error) {
      showNotice(
        "error",
        getApiErrorMessage(error),
      );
    } finally {
      setLoading(false);
    }
  }, [
    year,
    month,
    showNotice,
  ]);

  useEffect(() => {
    load();
  }, [load]);

  function openDialog() {
    setForm({
      ...EMPTY_FORM,
      anio: year,
      mes: month,
    });
    setDialogOpen(true);
  }

  async function createBudget() {
    if (
      !form.nombre.trim() ||
      Number(
        form.monto_presupuestado,
      ) <= 0
    ) {
      showNotice(
        "warning",
        "Completa el nombre y un monto mayor que cero.",
      );
      return;
    }

    setSaving(true);

    try {
      await crearPresupuestoCompra({
        nombre: form.nombre.trim(),
        anio: Number(form.anio),
        mes: Number(form.mes),
        proveedor_id:
          form.proveedor_id
            ? Number(
                form.proveedor_id,
              )
            : null,
        centro_costo:
          form.centro_costo.trim() ||
          null,
        categoria:
          form.categoria.trim() ||
          null,
        monto_presupuestado: Number(
          form.monto_presupuestado,
        ),
        umbral_alerta: Number(
          form.umbral_alerta,
        ),
        observaciones:
          form.observaciones.trim() ||
          null,
      });

      setDialogOpen(false);
      showNotice(
        "success",
        "Partida presupuestaria creada.",
      );
      await load();
    } catch (error) {
      showNotice(
        "error",
        getApiErrorMessage(error),
      );
    } finally {
      setSaving(false);
    }
  }

  const actions = (
    <>
      <TextField
        size="small"
        type="number"
        label="Año"
        value={year}
        onChange={(event) =>
          setYear(
            Number(
              event.target.value,
            ),
          )
        }
        sx={{ width: 110 }}
      />

      <TextField
        size="small"
        type="number"
        label="Mes"
        inputProps={{
          min: 1,
          max: 12,
        }}
        value={month}
        onChange={(event) =>
          setMonth(
            Number(
              event.target.value,
            ),
          )
        }
        sx={{ width: 100 }}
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
        startIcon={<AddIcon />}
        onClick={openDialog}
      >
        Nueva partida
      </Button>
    </>
  );

  return (
    <Box className="sgg-finance-page">
      <PageHeader
        title="Presupuesto de compras"
        subtitle={
          "Planificación y control de presupuesto versus ejecución real."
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

      <BudgetSummaryCards
        summary={data?.resumen}
      />

      <Card>
        <CardContent>
          <Typography
            variant="h6"
            sx={{ mb: 2 }}
          >
            Control presupuestario
          </Typography>

          {loading ? (
            <LoadingPanel
              minHeight={260}
            />
          ) : (
            <BudgetControlTable
              rows={asArray(
                data?.partidas,
              )}
            />
          )}
        </CardContent>
      </Card>

      <BudgetDialog
        open={dialogOpen}
        saving={saving}
        suppliers={suppliers}
        form={form}
        onClose={() =>
          setDialogOpen(false)
        }
        onChange={(patch) =>
          setForm(
            (currentForm) => ({
              ...currentForm,
              ...patch,
            }),
          )
        }
        onSave={createBudget}
      />
    </Box>
  );
}
