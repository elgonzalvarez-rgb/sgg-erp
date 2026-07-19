import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  InputAdornment,
  MenuItem,
  Snackbar,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import SearchIcon from "@mui/icons-material/Search";
import SwapVertIcon from "@mui/icons-material/SwapVert";
import { useNavigate } from "react-router-dom";

import PageHeader from "../../components/common/PageHeader";
import InventarioTable from "../../components/inventario/InventarioTable";
import {
  obtenerRepuestos,
  obtenerResumenInventario,
  registrarMovimiento,
} from "../../services/inventarioApi";


function money(value) {
  return Number(value || 0).toLocaleString(
    "es-CL",
    {
      style: "currency",
      currency: "CLP",
      maximumFractionDigits: 0,
    },
  );
}


const EMPTY_MOVEMENT = {
  tipo: "ENTRADA",
  cantidad: 1,
  motivo: "",
  referencia: "",
};


export default function InventarioPage() {
  const navigate = useNavigate();
  const [items, setItems] =
    useState([]);
  const [summary, setSummary] =
    useState(null);
  const [query, setQuery] =
    useState("");
  const [selected, setSelected] =
    useState(null);
  const [movement, setMovement] =
    useState(EMPTY_MOVEMENT);
  const [loading, setLoading] =
    useState(true);
  const [notice, setNotice] =
    useState({
      open: false,
      severity: "error",
      message: "",
    });

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [list, resume] =
        await Promise.all([
          obtenerRepuestos(),
          obtenerResumenInventario(),
        ]);

      setItems(
        Array.isArray(list)
          ? list
          : [],
      );
      setSummary(resume);
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message:
          "No fue posible cargar el inventario.",
      });
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  const filtered = useMemo(() => {
    const value =
      query.trim().toLowerCase();

    if (!value) {
      return items;
    }

    return items.filter(
      (item) =>
        [
          item.codigo,
          item.nombre,
          item.ubicacion,
          item.categoria,
        ]
          .filter(Boolean)
          .join(" ")
          .toLowerCase()
          .includes(value),
    );
  }, [items, query]);

  async function saveMovement() {
    try {
      await registrarMovimiento(
        selected.id,
        {
          ...movement,
          cantidad: Number(
            movement.cantidad,
          ),
        },
      );

      setSelected(null);
      setMovement(EMPTY_MOVEMENT);
      setNotice({
        open: true,
        severity: "success",
        message:
          "Movimiento registrado correctamente.",
      });

      await load();
    } catch (error) {
      setNotice({
        open: true,
        severity: "error",
        message:
          error?.response?.data?.error
            ?.message ||
          error?.response?.data
            ?.detail ||
          "No fue posible registrar el movimiento.",
      });
    }
  }

  const cards = [
    [
      "Productos activos",
      summary?.total_productos || 0,
      "Referencias disponibles",
    ],
    [
      "Stock crítico",
      summary?.productos_criticos ||
        0,
      "Requieren reposición",
    ],
    [
      "Sin stock",
      summary
        ?.productos_sin_stock || 0,
      "Disponibilidad agotada",
    ],
    [
      "Valorización",
      money(
        summary?.valorizacion,
      ),
      "Valor estimado en bodega",
    ],
  ];

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Bodega y repuestos"
        title="Inventario inteligente"
        subtitle={
          "Supervisa stock, alertas, valorización y movimientos desde una vista operacional unificada."
        }
        actions={
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={() =>
              navigate(
                "/inventario/nuevo",
              )
            }
          >
            Nuevo repuesto
          </Button>
        }
      />

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: {
            xs: "1fr",
            sm: "repeat(2, 1fr)",
            xl: "repeat(4, 1fr)",
          },
          gap: 2,
          mb: 2.5,
        }}
      >
        {cards.map(
          ([label, value, helper]) => (
            <Card key={label}>
              <CardContent>
                <Typography
                  variant="body2"
                  color="text.secondary"
                >
                  {label}
                </Typography>

                <Typography
                  variant="h5"
                  sx={{
                    mt: 0.5,
                    fontWeight: 800,
                  }}
                >
                  {value}
                </Typography>

                <Typography
                  variant="caption"
                  color="text.secondary"
                >
                  {helper}
                </Typography>
              </CardContent>
            </Card>
          ),
        )}
      </Box>

      <Card sx={{ mb: 2.5 }}>
        <CardContent>
          <Stack
            direction={{
              xs: "column",
              md: "row",
            }}
            alignItems={{
              xs: "stretch",
              md: "center",
            }}
            justifyContent="space-between"
            gap={2}
          >
            <Box>
              <Typography variant="h6">
                Catálogo de repuestos
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
              >
                {filtered.length} de{" "}
                {items.length} producto(s)
              </Typography>
            </Box>

            <TextField
              label="Buscar repuesto"
              placeholder={
                "Código, nombre, ubicación o categoría"
              }
              value={query}
              onChange={(event) =>
                setQuery(
                  event.target.value,
                )
              }
              sx={{
                width: {
                  xs: "100%",
                  md: 430,
                },
              }}
              slotProps={{
                input: {
                  startAdornment: (
                    <InputAdornment position="start">
                      <SearchIcon
                        fontSize="small"
                      />
                    </InputAdornment>
                  ),
                },
              }}
            />
          </Stack>
        </CardContent>
      </Card>

      <InventarioTable
        repuestos={filtered}
        loading={loading}
        actualizar={load}
        onMovement={setSelected}
      />

      <Dialog
        open={Boolean(selected)}
        onClose={() =>
          setSelected(null)
        }
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>
          Movimiento de inventario
        </DialogTitle>

        <DialogContent>
          <Typography
            color="text.secondary"
            sx={{ mb: 2 }}
          >
            {selected?.codigo} ·{" "}
            {selected?.nombre}
          </Typography>

          <Stack gap={2}>
            <TextField
              select
              label="Tipo de movimiento"
              value={movement.tipo}
              onChange={(event) =>
                setMovement(
                  (current) => ({
                    ...current,
                    tipo:
                      event.target.value,
                  }),
                )
              }
            >
              <MenuItem value="ENTRADA">
                Entrada
              </MenuItem>
              <MenuItem value="SALIDA">
                Salida
              </MenuItem>
              <MenuItem value="AJUSTE">
                Ajuste de stock
              </MenuItem>
            </TextField>

            <TextField
              type="number"
              label={
                movement.tipo ===
                "AJUSTE"
                  ? "Nuevo stock"
                  : "Cantidad"
              }
              value={movement.cantidad}
              onChange={(event) =>
                setMovement(
                  (current) => ({
                    ...current,
                    cantidad:
                      event.target.value,
                  }),
                )
              }
              slotProps={{
                htmlInput: {
                  min: 0,
                },
              }}
            />

            <TextField
              label="Motivo del movimiento"
              value={movement.motivo}
              onChange={(event) =>
                setMovement(
                  (current) => ({
                    ...current,
                    motivo:
                      event.target.value,
                  }),
                )
              }
            />

            <TextField
              label="Referencia o documento"
              value={
                movement.referencia
              }
              onChange={(event) =>
                setMovement(
                  (current) => ({
                    ...current,
                    referencia:
                      event.target.value,
                  }),
                )
              }
            />
          </Stack>
        </DialogContent>

        <DialogActions>
          <Button
            onClick={() =>
              setSelected(null)
            }
          >
            Cancelar
          </Button>

          <Button
            variant="contained"
            startIcon={<SwapVertIcon />}
            disabled={
              movement.motivo
                .trim()
                .length < 3
            }
            onClick={saveMovement}
          >
            Registrar movimiento
          </Button>
        </DialogActions>
      </Dialog>

      <Snackbar
        open={notice.open}
        autoHideDuration={5000}
        onClose={() =>
          setNotice((current) => ({
            ...current,
            open: false,
          }))
        }
      >
        <Alert
          severity={notice.severity}
          variant="filled"
        >
          {String(notice.message)}
        </Alert>
      </Snackbar>
    </Box>
  );
}
