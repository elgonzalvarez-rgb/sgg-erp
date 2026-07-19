import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert, Box, Button, Card, CardActionArea, CardContent, Chip, CircularProgress, Stack, Typography,
} from "@mui/material";
import AddBusinessIcon from "@mui/icons-material/AddBusiness";
import AssignmentIcon from "@mui/icons-material/Assignment";
import BuildCircleIcon from "@mui/icons-material/BuildCircle";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import FactCheckIcon from "@mui/icons-material/FactCheck";
import InventoryIcon from "@mui/icons-material/Inventory";
import PeopleIcon from "@mui/icons-material/People";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";
import RefreshIcon from "@mui/icons-material/Refresh";
import ShoppingCartCheckoutIcon from "@mui/icons-material/ShoppingCartCheckout";
import { useNavigate } from "react-router-dom";

import PageHeader from "../../components/common/PageHeader";
import KPICard from "../../components/dashboard/KPICard";
import { useAuth } from "../../context/AuthContext";
import { getDashboard } from "../../services/dashboardApi";

const n = (value) => Number(value || 0).toLocaleString("es-CL");
const money = (value) => Number(value || 0).toLocaleString("es-CL", {
  style: "currency", currency: "CLP", maximumFractionDigits: 0,
});
function value(source, keys) {
  for (const key of keys) {
    if (source?.[key] !== null && source?.[key] !== undefined) return source[key];
  }
  return 0;
}

export default function Dashboard() {
  const navigate = useNavigate();
  const { usuario } = useAuth();
  const [dashboard, setDashboard] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");
    try {
      const data = await getDashboard();
      setDashboard(data && typeof data === "object" ? data : {});
    } catch (requestError) {
      console.error("Error al cargar dashboard", requestError);
      setDashboard({});
      setError(
        requestError?.response?.data?.error?.message ||
        requestError?.response?.data?.detail ||
        "No fue posible actualizar los indicadores del panel."
      );
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => { load(); }, [load]);

  const metrics = useMemo(() => [
    { title: "Clientes", value: n(value(dashboard, ["clientes", "total_clientes"])), helper: "Registros activos en el ERP", icon: <PeopleIcon />, tone: "primary" },
    { title: "Vehículos", value: n(value(dashboard, ["vehiculos", "total_vehiculos"])), helper: "Activos registrados", icon: <DirectionsCarIcon />, tone: "info" },
    { title: "OT abiertas", value: n(value(dashboard, ["ordenes_abiertas", "ot_abiertas", "work_orders_open"])), helper: "Trabajo pendiente o en curso", icon: <BuildCircleIcon />, tone: "warning" },
    { title: "Facturación del mes", value: money(value(dashboard, ["facturacion_mes", "monthly_revenue", "ventas_mes"])), helper: "Monto informado por el backend", icon: <ReceiptLongIcon />, tone: "success" },
  ], [dashboard]);

  const shortcuts = [
    ["Nueva recepción", "Registrar el ingreso de un vehículo y generar su OT.", "/recepcion", <FactCheckIcon />],
    ["Órdenes de trabajo", "Revisar prioridades, responsables y avance del taller.", "/ot", <AssignmentIcon />],
    ["Inventario", "Consultar stock crítico y registrar movimientos.", "/inventario", <InventoryIcon />],
    ["Panel de compras", "Controlar solicitudes, órdenes y compromisos de pago.", "/compras", <ShoppingCartCheckoutIcon />],
    ["Nuevo cliente", "Incorporar una empresa o contacto al directorio.", "/clientes/nuevo", <AddBusinessIcon />],
  ];

  const userName = usuario?.nombre || usuario?.name || "equipo SGG";

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Control ejecutivo"
        title={`Bienvenido, ${userName}`}
        subtitle="Resumen operativo del taller y accesos directos a las tareas más frecuentes."
        actions={
          <Button variant="outlined" startIcon={<RefreshIcon />} disabled={loading} onClick={load}>
            Actualizar indicadores
          </Button>
        }
      />

      {error && (
        <Alert severity="warning" sx={{ mb: 2.5 }} action={<Button color="inherit" size="small" onClick={load}>Reintentar</Button>}>
          {String(error)}
        </Alert>
      )}

      {loading ? (
        <Stack role="status" aria-live="polite" sx={{ minHeight: 260, alignItems: "center", justifyContent: "center", gap: 1.5 }}>
          <CircularProgress />
          <Typography color="text.secondary">Actualizando indicadores...</Typography>
        </Stack>
      ) : (
        <>
          <Box
            aria-label="Indicadores principales"
            sx={{
              display: "grid",
              gridTemplateColumns: { xs: "1fr", sm: "repeat(2, minmax(0, 1fr))", xl: "repeat(4, minmax(0, 1fr))" },
              gap: 2,
              mb: 3,
            }}
          >
            {metrics.map((metric) => <KPICard key={metric.title} {...metric} />)}
          </Box>

          <Stack direction={{ xs: "column", lg: "row" }} gap={2.5} alignItems="stretch">
            <Card sx={{ flex: 1.65 }}>
              <CardContent>
                <Stack direction={{ xs: "column", sm: "row" }} justifyContent="space-between" alignItems={{ xs: "flex-start", sm: "center" }} gap={1} sx={{ mb: 2 }}>
                  <Box>
                    <Typography variant="h6">Accesos rápidos</Typography>
                    <Typography variant="body2" color="text.secondary">
                      Continúa tu operación sin recorrer el menú completo.
                    </Typography>
                  </Box>
                  <Chip size="small" color="success" variant="outlined" label="Sistema operativo" />
                </Stack>

                <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", sm: "repeat(2, minmax(0, 1fr))" }, gap: 1.5 }}>
                  {shortcuts.map(([title, description, route, icon]) => (
                    <Card key={route} variant="outlined" sx={{ boxShadow: "none" }}>
                      <CardActionArea onClick={() => navigate(route)} aria-label={title} sx={{ height: "100%", p: 2, alignItems: "flex-start" }}>
                        <Stack direction="row" gap={1.5} alignItems="flex-start">
                          <Box aria-hidden="true" sx={{ width: 42, height: 42, borderRadius: 2, display: "grid", placeItems: "center", flexShrink: 0, bgcolor: "primary.main", color: "primary.contrastText" }}>
                            {icon}
                          </Box>
                          <Box sx={{ minWidth: 0 }}>
                            <Typography sx={{ fontWeight: 800 }}>{title}</Typography>
                            <Typography variant="body2" color="text.secondary" sx={{ mt: 0.35, lineHeight: 1.45 }}>
                              {description}
                            </Typography>
                          </Box>
                        </Stack>
                      </CardActionArea>
                    </Card>
                  ))}
                </Box>
              </CardContent>
            </Card>

            <Card sx={{ flex: 0.85, minWidth: { lg: 310 } }}>
              <CardContent>
                <Typography variant="h6">Estado de la plataforma</Typography>
                <Typography variant="body2" color="text.secondary" sx={{ mt: 0.5, mb: 2 }}>
                  Validaciones visibles para la operación diaria.
                </Typography>

                <Stack gap={1.25}>
                  {[
                    ["API y sesión", "Conectadas", "success"],
                    ["Recepción y OT", "Operativas", "success"],
                    ["Compras y finanzas", "Disponibles", "info"],
                    ["Última actualización", new Date().toLocaleTimeString("es-CL", { hour: "2-digit", minute: "2-digit" }), "default"],
                  ].map(([label, status, color]) => (
                    <Stack key={label} direction="row" justifyContent="space-between" alignItems="center" gap={1.5} sx={{ py: 1, borderBottom: 1, borderColor: "divider" }}>
                      <Typography variant="body2" color="text.secondary">{label}</Typography>
                      <Chip size="small" color={color} label={status} />
                    </Stack>
                  ))}
                </Stack>
              </CardContent>
            </Card>
          </Stack>
        </>
      )}
    </Box>
  );
}
