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
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import RefreshIcon from "@mui/icons-material/Refresh";

import EntryDialog from "../../components/compras/cashFlowProjection/EntryDialog";
import ProjectionSummaryCards from "../../components/compras/cashFlowProjection/ProjectionSummaryCards";
import ProjectionTable from "../../components/compras/cashFlowProjection/ProjectionTable";
import ScenarioDialog from "../../components/compras/cashFlowProjection/ScenarioDialog";
import {
  errorMessage,
} from "../../components/compras/cashFlowProjection/utils";
import {
  agregarMovimientoFlujoCaja,
  crearEscenarioFlujoCaja,
  listarEscenariosFlujoCaja,
  obtenerProyeccionFlujoCaja,
} from "../../services/purchasingApi";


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
  const [notice, setNotice] =
    useState(null);
  const [scenarioOpen, setScenarioOpen] =
    useState(false);
  const [entryOpen, setEntryOpen] =
    useState(false);
  const [scenarioForm, setScenarioForm] =
    useState({ ...EMPTY_SCENARIO });
  const [entryForm, setEntryForm] =
    useState({ ...EMPTY_ENTRY });

  const loadScenarios =
    useCallback(async () => {
      setLoading(true);

      try {
        const data =
          await listarEscenariosFlujoCaja();

        const rows = Array.isArray(data)
          ? data
          : [];

        setScenarios(rows);

        if (
          !selectedId &&
          rows.length
        ) {
          setSelectedId(rows[0].id);
        }
      } catch (error) {
        setNotice({
          severity: "error",
          message: errorMessage(error),
        });
      } finally {
        setLoading(false);
      }
    }, [selectedId]);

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
        setNotice({
          severity: "error",
          message: errorMessage(error),
        });
      } finally {
        setLoading(false);
      }
    }, [selectedId]);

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
      setNotice({
        severity: "warning",
        message:
          "Ingresa el nombre del escenario.",
      });
      return;
    }

    setSaving(true);

    try {
      const created =
        await crearEscenarioFlujoCaja({
          nombre:
            scenarioForm.nombre.trim(),
          descripcion:
            scenarioForm.descripcion.trim() ||
            null,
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
      setNotice({
        severity: "success",
        message: "Escenario creado.",
      });
      await loadScenarios();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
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
      setNotice({
        severity: "warning",
        message:
          "Completa fecha, descripción y monto.",
      });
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
      setNotice({
        severity: "success",
        message:
          "Movimiento proyectado agregado.",
      });
      await loadScenarios();
      await loadProjection();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setSaving(false);
    }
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
            Flujo de caja proyectado
          </Typography>

          <Typography color="text.secondary">
            Escenarios, ingresos, egresos
            y alertas de déficit.
          </Typography>
        </Box>

        <Stack
          direction="row"
          gap={1}
          flexWrap="wrap"
        >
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
            <Stack
              sx={{
                minHeight: 280,
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <CircularProgress />
            </Stack>
          ) : (
            <ProjectionTable
              rows={
                Array.isArray(
                  projection?.flujo_diario,
                )
                  ? projection.flujo_diario
                  : []
              }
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
