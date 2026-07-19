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
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import RefreshIcon from "@mui/icons-material/Refresh";

import LoadingPanel from "../../components/common/LoadingPanel";
import PageHeader from "../../components/common/PageHeader";
import EntryDialog from "../../components/compras/cashFlowProjection/EntryDialog";
import ProjectionSummaryCards from "../../components/compras/cashFlowProjection/ProjectionSummaryCards";
import ProjectionTable from "../../components/compras/cashFlowProjection/ProjectionTable";
import ScenarioDialog from "../../components/compras/cashFlowProjection/ScenarioDialog";
import useNotice from "../../hooks/useNotice";
import {
  getApiErrorMessage,
} from "../../utils/apiErrors";
import {
  asArray,
} from "../../utils/collections";
import {
  agregarMovimientoFlujoCaja,
  crearEscenarioFlujoCaja,
  listarEscenariosFlujoCaja,
  obtenerProyeccionFlujoCaja,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
const EMPTY_SCENARIO = {
  nombre: "",
  descripcion: "",
  saldo_inicial: 0,
  horizonte_dias: 30,
};

const EMPTY_ENTRY = {
  fecha: "",
  tipo: "INGRESO",
  categoria: "",
  descripcion: "",
  monto: 0,
  probabilidad: 100,
  referencia: "",
};


export default function FlujoCajaProyectadoPage() {
  const [scenarios, setScenarios] =
    useState([]);
  const [selectedId, setSelectedId] =
    useState("");
  const [projection, setProjection] =
    useState(null);
  const [loading, setLoading] =
    useState(true);
  const [saving, setSaving] =
    useState(false);
  const [scenarioOpen, setScenarioOpen] =
    useState(false);
  const [entryOpen, setEntryOpen] =
    useState(false);
  const [scenarioForm, setScenarioForm] =
    useState({ ...EMPTY_SCENARIO });
  const [entryForm, setEntryForm] =
    useState({ ...EMPTY_ENTRY });
  const {
    notice,
    showNotice,
    clearNotice,
  } = useNotice();

  const loadScenarios =
    useCallback(async () => {
      setLoading(true);

      try {
        const rows = asArray(
          await listarEscenariosFlujoCaja(),
        );

        setScenarios(rows);

        if (
          !selectedId &&
          rows.length
        ) {
          setSelectedId(rows[0].id);
        }
      } catch (error) {
        showNotice(
          "error",
          getApiErrorMessage(error),
        );
      } finally {
        setLoading(false);
      }
    }, [
      selectedId,
      showNotice,
    ]);

  const loadProjection =
    useCallback(async () => {
      if (!selectedId) {
        setProjection(null);
        return;
      }

      setLoading(true);

      try {
        setProjection(
          await obtenerProyeccionFlujoCaja(
            selectedId,
          ),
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
      selectedId,
      showNotice,
    ]);

  useEffect(() => {
    loadScenarios();
  }, [loadScenarios]);

  useEffect(() => {
    loadProjection();
  }, [loadProjection]);

  async function createScenario() {
    if (
      !scenarioForm.nombre.trim()
    ) {
      showNotice(
        "warning",
        "Ingresa el nombre del escenario.",
      );
      return;
    }

    setSaving(true);

    try {
      const created =
        await crearEscenarioFlujoCaja({
          nombre:
            scenarioForm.nombre.trim(),
          descripcion:
            scenarioForm.descripcion
              .trim() || null,
          saldo_inicial: Number(
            scenarioForm.saldo_inicial,
          ),
          horizonte_dias: Number(
            scenarioForm.horizonte_dias,
          ),
        });

      setScenarioOpen(false);
      setScenarioForm({
        ...EMPTY_SCENARIO,
      });
      setSelectedId(created.id);
      showNotice(
        "success",
        "Escenario creado.",
      );
      await loadScenarios();
    } catch (error) {
      showNotice(
        "error",
        getApiErrorMessage(error),
      );
    } finally {
      setSaving(false);
    }
  }

  async function addEntry() {
    if (
      !selectedId ||
      !entryForm.fecha ||
      !entryForm.descripcion.trim() ||
      Number(entryForm.monto) <= 0
    ) {
      showNotice(
        "warning",
        "Completa fecha, descripción y monto.",
      );
      return;
    }

    setSaving(true);

    try {
      await agregarMovimientoFlujoCaja(
        selectedId,
        {
          fecha: entryForm.fecha,
          tipo: entryForm.tipo,
          categoria:
            entryForm.categoria.trim() ||
            null,
          descripcion:
            entryForm.descripcion.trim(),
          monto: Number(
            entryForm.monto,
          ),
          probabilidad: Number(
            entryForm.probabilidad,
          ),
          referencia:
            entryForm.referencia.trim() ||
            null,
        },
      );

      setEntryOpen(false);
      setEntryForm({
        ...EMPTY_ENTRY,
      });
      showNotice(
        "success",
        "Movimiento proyectado agregado.",
      );
      await loadScenarios();
      await loadProjection();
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
      <FormControl
        size="small"
        sx={{ minWidth: 230 }}
      >
        <InputLabel>
          Escenario
        </InputLabel>

        <Select
          label="Escenario"
          value={selectedId}
          onChange={(event) =>
            setSelectedId(
              event.target.value,
            )
          }
        >
          {scenarios.map(
            (scenario) => (
              <MenuItem
                key={scenario.id}
                value={scenario.id}
              >
                {scenario.nombre}
              </MenuItem>
            ),
          )}
        </Select>
      </FormControl>

      <Button
        variant="outlined"
        startIcon={<RefreshIcon />}
        onClick={loadProjection}
        disabled={!selectedId}
      >
        Actualizar
      </Button>

      <Button
        variant="outlined"
        startIcon={<AddIcon />}
        onClick={() =>
          setEntryOpen(true)
        }
        disabled={!selectedId}
      >
        Movimiento
      </Button>

      <Button
        variant="contained"
        startIcon={<AddIcon />}
        onClick={() =>
          setScenarioOpen(true)
        }
      >
        Escenario
      </Button>
    </>
  );

  return (
    <Box className="sgg-finance-page">
      <PageHeader
        title="Flujo de caja proyectado"
        subtitle={
          "Escenarios, ingresos, egresos y alertas de déficit."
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

      {projection?.resumen
        ?.dias_en_deficit > 0 && (
        <Alert
          severity="error"
          sx={{ mb: 2 }}
        >
          El escenario presenta{" "}
          {
            projection.resumen
              .dias_en_deficit
          }{" "}
          día(s) con déficit. Primera
          fecha:{" "}
          {
            projection.resumen
              .primera_fecha_deficit
          }.
        </Alert>
      )}

      <ProjectionSummaryCards
        summary={projection?.resumen}
      />

      <Card>
        <CardContent>
          <Typography
            variant="h6"
            sx={{ mb: 2 }}
          >
            Proyección diaria
          </Typography>

          {loading ? (
            <LoadingPanel
              minHeight={280}
            />
          ) : (
            <ProjectionTable
              rows={asArray(
                projection
                  ?.flujo_diario,
              )}
            />
          )}
        </CardContent>
      </Card>

      <ScenarioDialog
        open={scenarioOpen}
        saving={saving}
        form={scenarioForm}
        onClose={() =>
          setScenarioOpen(false)
        }
        onChange={(patch) =>
          setScenarioForm(
            (current) => ({
              ...current,
              ...patch,
            }),
          )
        }
        onSave={createScenario}
      />

      <EntryDialog
        open={entryOpen}
        saving={saving}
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
        onSave={addEntry}
      />
    </Box>
  );
}
