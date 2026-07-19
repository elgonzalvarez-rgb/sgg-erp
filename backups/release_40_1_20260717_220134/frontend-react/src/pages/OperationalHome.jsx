import {
  Assignment as AssignmentIcon,
  BuildCircle as BuildCircleIcon,
  DirectionsCar as DirectionsCarIcon,
  FactCheck as FactCheckIcon,
  Inventory2 as InventoryIcon,
  People as PeopleIcon,
  RequestQuote as RequestQuoteIcon,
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
import { Link } from "react-router-dom";

import { useAuth } from "../context/AuthContext";

const MODULES = [
  { label: "Recepción", description: "Registrar ingresos y checklist inicial.", route: "/recepcion", permission: "receptions.view", icon: <FactCheckIcon /> },
  { label: "Órdenes de trabajo", description: "Consultar y actualizar trabajos del taller.", route: "/ot", permission: "work_orders.view", icon: <AssignmentIcon /> },
  { label: "Control del taller", description: "Revisar carga operativa y avance técnico.", route: "/control-taller", permission: "receptions.view", icon: <BuildCircleIcon /> },
  { label: "Cotizaciones", description: "Preparar y gestionar aprobaciones de clientes.", route: "/cotizaciones", permission: "work_orders.view", icon: <RequestQuoteIcon /> },
  { label: "Inventario", description: "Consultar disponibilidad y movimientos.", route: "/inventario", permission: "inventory.view", icon: <InventoryIcon /> },
  { label: "Vehículos", description: "Consultar activos y antecedentes técnicos.", route: "/vehiculos", permission: "vehicles.view", icon: <DirectionsCarIcon /> },
  { label: "Clientes", description: "Consultar información comercial y de contacto.", route: "/clientes", permission: "clients.view", icon: <PeopleIcon /> },
];

export default function OperationalHome() {
  const { usuario, hasPermission } = useAuth();
  const visibleModules = MODULES.filter((module) => hasPermission(module.permission));

  return (
    <Stack spacing={2.5}>
      <Box>
        <Stack direction={{ xs: "column", sm: "row" }} spacing={1} justifyContent="space-between" alignItems={{ sm: "center" }}>
          <Box>
            <Typography variant="h4" component="h1" fontWeight={900}>Mi operación</Typography>
            <Typography color="text.secondary">
              Acceso directo a las funciones habilitadas para tu rol.
            </Typography>
          </Box>
          <Chip label={usuario?.role?.name || "Usuario"} variant="outlined" />
        </Stack>
      </Box>

      <Alert severity="info">
        El dashboard ejecutivo está reservado al gerente o líder máximo del área de mantenimiento.
      </Alert>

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
    </Stack>
  );
}
