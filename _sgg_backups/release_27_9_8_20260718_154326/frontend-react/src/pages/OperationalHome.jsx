import {
  Assignment as AssignmentIcon,
  BuildCircle as BuildCircleIcon,
  DirectionsCar as DirectionsCarIcon,
  FactCheck as FactCheckIcon,
  Inventory2 as InventoryIcon,
  People as PeopleIcon,
  RequestQuote as RequestQuoteIcon,
  ShoppingCartCheckout as ShoppingCartCheckoutIcon,
  AccountBalanceWallet as AccountBalanceWalletIcon,
  ManageAccounts as ManageAccountsIcon,
} from "@mui/icons-material";
import {
  Alert,
  Box,
  Button,
  Card,
  CardActionArea,
  CardContent,
  Chip,
  Grid,
  Stack,
  Typography,
} from "@mui/material";
import { Link, Navigate } from "react-router-dom";

import { useAuth } from "../context/AuthContext";
import { getProfileExperience } from "../experience/profileExperience";

const MODULES = [
  { label: "Operación integral", description: "Gestiona carga, prioridades y trabajos del taller.", route: "/operacion-integral", permission: "work_orders.view", icon: <BuildCircleIcon /> },
  { label: "Recepción", description: "Registrar ingresos, daños y checklist inicial.", route: "/recepcion", permission: "receptions.view", icon: <FactCheckIcon /> },
  { label: "Órdenes de trabajo", description: "Consultar, iniciar, pausar y controlar trabajos.", route: "/ot", permission: "work_orders.view", icon: <AssignmentIcon /> },
  { label: "Cotizaciones", description: "Preparar y gestionar aprobaciones de clientes.", route: "/cotizaciones", permission: "work_orders.view", icon: <RequestQuoteIcon /> },
  { label: "Inventario", description: "Consultar disponibilidad, reservas y movimientos.", route: "/inventario", permission: "inventory.view", icon: <InventoryIcon /> },
  { label: "Compras", description: "Gestionar solicitudes y órdenes de abastecimiento.", route: "/compras", permission: "inventory.view", icon: <ShoppingCartCheckoutIcon /> },
  { label: "Finanzas", description: "Revisar compromisos, pagos y flujo de caja.", route: "/compras/tesoreria", permission: "inventory.view", icon: <AccountBalanceWalletIcon /> },
  { label: "Vehículos y Equipos", description: "Consultar activos e historial técnico.", route: "/vehiculos", permission: "vehicles.view", icon: <DirectionsCarIcon /> },
  { label: "Clientes", description: "Consultar información comercial y de contacto.", route: "/clientes", permission: "clients.view", icon: <PeopleIcon /> },
  { label: "Usuarios", description: "Administrar accesos, roles y permisos.", route: "/usuarios", permission: "users.view", icon: <ManageAccountsIcon /> },
];

export default function OperationalHome() {
  const { usuario, hasPermission } = useAuth();
  if (usuario?.role?.code === "MECHANIC") {
    return <Navigate to="/mi-trabajo" replace />;
  }
  const profile = getProfileExperience(usuario);
  const visibleModules = MODULES.filter((module) => hasPermission(module.permission));

  return (
    <Stack spacing={2.5}>
      <Card variant="outlined" sx={{ overflow: "hidden" }}>
        <Box sx={{ p: { xs: 2, sm: 3 }, bgcolor: `${profile.accent}.main`, color: `${profile.accent}.contrastText` }}>
          <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} justifyContent="space-between" alignItems={{ sm: "center" }}>
            <Box>
              <Typography variant="h4" component="h1" fontWeight={900}>{profile.title}</Typography>
              <Typography sx={{ opacity: 0.9 }}>{profile.subtitle}</Typography>
            </Box>
            <Chip label={usuario?.role?.name || usuario?.rol?.nombre || "Usuario"} sx={{ bgcolor: "rgba(255,255,255,.16)", color: "inherit" }} />
          </Stack>
        </Box>
        <CardContent>
          <Grid container spacing={1.25}>
            {profile.highlights.map((item) => (
              <Grid item xs={6} md={3} key={item}>
                <Box sx={{ p: 1.5, minHeight: 72, border: 1, borderColor: "divider", borderRadius: 2, bgcolor: "background.default" }}>
                  <Typography variant="body2" fontWeight={800}>{item}</Typography>
                  <Typography variant="caption" color="text.secondary">Acceso preparado para el piloto</Typography>
                </Box>
              </Grid>
            ))}
          </Grid>
        </CardContent>
      </Card>

      <Alert severity="info">
        Esta vista se adapta al perfil y conserva la validación de permisos en el backend.
      </Alert>

      <Box>
        <Typography variant="h6" fontWeight={900}>Acciones disponibles</Typography>
        <Typography variant="body2" color="text.secondary">Solo se muestran módulos autorizados para tu cuenta.</Typography>
      </Box>

      <Grid container spacing={2}>
        {visibleModules.map((module) => (
          <Grid item xs={12} sm={6} lg={4} key={module.route}>
            <Card variant="outlined" sx={{ height: "100%" }}>
              <CardActionArea component={Link} to={module.route} sx={{ height: "100%" }}>
                <CardContent>
                  <Stack spacing={1.25}>
                    <Box sx={{ color: "primary.main" }}>{module.icon}</Box>
                    <Typography variant="h6" fontWeight={850}>{module.label}</Typography>
                    <Typography variant="body2" color="text.secondary">{module.description}</Typography>
                    <Button component="span" size="small" sx={{ alignSelf: "flex-start", px: 0 }}>Abrir módulo</Button>
                  </Stack>
                </CardContent>
              </CardActionArea>
            </Card>
          </Grid>
        ))}
      </Grid>

      {visibleModules.length === 0 && (
        <Alert severity="warning">Tu perfil no tiene módulos operativos habilitados. Solicita al administrador revisar tus permisos.</Alert>
      )}
    </Stack>
  );
}
