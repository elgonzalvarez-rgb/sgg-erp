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
  Chip,
  CircularProgress,
  Grid,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  Typography,
} from "@mui/material";
import Inventory2Icon from "@mui/icons-material/Inventory2";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";
import RefreshIcon from "@mui/icons-material/Refresh";
import ShoppingCartIcon from "@mui/icons-material/ShoppingCart";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import { useNavigate } from "react-router-dom";

import {
  obtenerDashboardCompras,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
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


function KpiCard({
  title,
  value,
  subtitle,
  icon,
  severity = "primary",
}) {
  return (
    <Card sx={{ height: "100%" }}>
      <CardContent>
        <Stack
          direction="row"
          gap={2}
         sx={{ justifyContent: "space-between", alignItems: "flex-start", }}>
          <Box>
            <Typography
              color="text.secondary"
              variant="body2"
            >
              {title}
            </Typography>
            <Typography
              variant="h4"
              sx={{ fontWeight: 700, mt: 0.5 }}
            >
              {value}
            </Typography>
            {subtitle && (
              <Typography
                color="text.secondary"
                variant="caption"
              >
                {subtitle}
              </Typography>
            )}
          </Box>

          <Chip
            color={severity}
            icon={icon}
            label=""
            sx={{
              "& .MuiChip-label": {
                display: "none",
              },
              "& .MuiChip-icon": {
                ml: 1,
                mr: 1,
              },
            }}
          />
        </Stack>
      </CardContent>
    </Card>
  );
}


export default function ComprasDashboardPage() {
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      setData(await obtenerDashboardCompras());
    } catch (requestError) {
      setError(
        requestError?.response?.data?.detail ||
          requestError?.response?.data?.error?.message ||
          "No fue posible cargar el dashboard de compras.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  if (loading) {
    return (
      <Stack
        sx={{
          minHeight: "55vh",
          alignItems: "center",
          justifyContent: "center",
          gap: 2,
        }}
      >
        <CircularProgress />
        <Typography color="text.secondary">
          Cargando indicadores de compras...
        </Typography>
      </Stack>
    );
  }

  const summary = data?.resumen || {};
  const suggestions = Array.isArray(data?.reposicion)
    ? data.reposicion
    : [];

  return (
    <Box className="sgg-finance-page">
      <Stack
        direction={{
          xs: "column",
          md: "row",
        }}
        gap={2}
        sx={{ justifyContent: "space-between", alignItems: {
          xs: "stretch",
          md: "center",
        },  mb: 3 }}
      >
        <Box>
          <Typography
            variant="h4"
            sx={{ fontWeight: 700 }}
          >
            Compras e Inventario
          </Typography>
          <Typography color="text.secondary">
            Centro de abastecimiento e inventario: compras, stock crítico, recepción y reposición.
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
            variant="outlined"
            startIcon={<Inventory2Icon />}
            onClick={() => navigate("/compras/inventario")}
          >
            Ver inventario
          </Button>
          <Button
            variant="contained"
            startIcon={<ShoppingCartIcon />}
            onClick={() =>
              navigate("/compras/ordenes")
            }
          >
            Ver órdenes
          </Button>
        </Stack>
      </Stack>

      {error && (
        <Alert severity="error" sx={{ mb: 2 }}>
          {error}
        </Alert>
      )}

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <KpiCard
            title="Compras del mes"
            value={money(summary.compras_mes)}
            subtitle="Órdenes aprobadas o recibidas"
            icon={<ReceiptLongIcon />}
            severity="primary"
          />
        </Grid>

        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <KpiCard
            title="Pendientes de recepción"
            value={
              summary.ordenes_pendientes_recepcion || 0
            }
            subtitle="Aprobadas y parciales"
            icon={<LocalShippingIcon />}
            severity="warning"
          />
        </Grid>

        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <KpiCard
            title="Stock crítico"
            value={summary.stock_critico || 0}
            subtitle="En mínimo o bajo mínimo"
            icon={<WarningAmberIcon />}
            severity="warning"
          />
        </Grid>

        <Grid size={{ xs: 12, sm: 6, lg: 3 }}>
          <KpiCard
            title="Sin stock"
            value={summary.sin_stock || 0}
            subtitle="Requieren atención inmediata"
            icon={<Inventory2Icon />}
            severity="error"
          />
        </Grid>
      </Grid>

      <Grid container spacing={2} sx={{ mb: 3 }}>
        <Grid size={{ xs: 6, md: 2 }}>
          <KpiCard
            title="Proveedores"
            value={summary.proveedores_activos || 0}
          />
        </Grid>
        <Grid size={{ xs: 6, md: 2 }}>
          <KpiCard
            title="Borradores"
            value={summary.ordenes_borrador || 0}
          />
        </Grid>
        <Grid size={{ xs: 6, md: 2 }}>
          <KpiCard
            title="Enviadas"
            value={summary.ordenes_enviadas || 0}
          />
        </Grid>
        <Grid size={{ xs: 6, md: 2 }}>
          <KpiCard
            title="Aprobadas"
            value={summary.ordenes_aprobadas || 0}
          />
        </Grid>
        <Grid size={{ xs: 6, md: 2 }}>
          <KpiCard
            title="Recepción parcial"
            value={
              summary.ordenes_recepcion_parcial || 0
            }
          />
        </Grid>
      </Grid>

      <Card>
        <CardContent>
          <Stack
            direction={{
              xs: "column",
              sm: "row",
            }}
            gap={1}
            sx={{ justifyContent: "space-between",  mb: 2 }}
          >
            <Box>
              <Typography variant="h6">
                Sugerencias de reposición
              </Typography>
              <Typography
                variant="body2"
                color="text.secondary"
              >
                Repuestos cuyo stock está en el mínimo o por debajo.
              </Typography>
            </Box>

            <Button
              onClick={() =>
                navigate("/compras/inventario")
              }
            >
              Abrir inventario
            </Button>
          </Stack>

          {!suggestions.length ? (
            <Alert severity="success">
              No existen repuestos con reposición pendiente.
            </Alert>
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>Repuesto</TableCell>
                    <TableCell align="right">
                      Stock
                    </TableCell>
                    <TableCell align="right">
                      Mínimo
                    </TableCell>
                    <TableCell align="right">
                      Sugerido
                    </TableCell>
                    <TableCell>
                      Proveedor sugerido
                    </TableCell>
                    <TableCell align="right">
                      Precio ref.
                    </TableCell>
                    <TableCell align="right">
                      Entrega
                    </TableCell>
                  </TableRow>
                </TableHead>

                <TableBody>
                  {suggestions.map((item) => (
                    <TableRow
                      key={item.repuesto_id}
                      hover
                    >
                      <TableCell>
                        <Typography
                          sx={{ fontWeight: 600 }}
                        >
                          {item.codigo} · {item.nombre}
                        </Typography>
                        <Typography
                          variant="caption"
                          color="text.secondary"
                        >
                          {item.marca || "Sin marca"}
                        </Typography>
                      </TableCell>

                      <TableCell align="right">
                        <Chip
                          size="small"
                          color={
                            Number(item.stock_actual) <= 0
                              ? "error"
                              : "warning"
                          }
                          label={item.stock_actual}
                        />
                      </TableCell>

                      <TableCell align="right">
                        {item.stock_minimo}
                      </TableCell>

                      <TableCell align="right">
                        <strong>
                          {item.cantidad_sugerida}
                        </strong>
                      </TableCell>

                      <TableCell>
                        {item.proveedor_preferido ||
                          "Sin proveedor asignado"}
                      </TableCell>

                      <TableCell align="right">
                        {item.precio_referencia == null
                          ? "—"
                          : money(
                              item.precio_referencia,
                            )}
                      </TableCell>

                      <TableCell align="right">
                        {item.plazo_entrega_dias == null
                          ? "—"
                          : `${item.plazo_entrega_dias} día(s)`}
                      </TableCell>
                    </TableRow>
                  ))}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>
    </Box>
  );
}
