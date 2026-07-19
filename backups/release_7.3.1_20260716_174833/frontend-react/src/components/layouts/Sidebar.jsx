import {
  Box, Divider, Drawer, List, ListItemButton, ListItemIcon, ListItemText, Toolbar, Typography,
} from "@mui/material";
import DashboardIcon from "@mui/icons-material/Dashboard";
import AssignmentIcon from "@mui/icons-material/Assignment";
import CalendarMonthIcon from "@mui/icons-material/CalendarMonth";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import PeopleIcon from "@mui/icons-material/People";
import InventoryIcon from "@mui/icons-material/Inventory";
import FactCheckIcon from "@mui/icons-material/FactCheck";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import AccountBalanceIcon from "@mui/icons-material/AccountBalance";
import SyncAltIcon from "@mui/icons-material/SyncAlt";
import AssessmentIcon from "@mui/icons-material/Assessment";
import SavingsIcon from "@mui/icons-material/Savings";
import TimelineIcon from "@mui/icons-material/Timeline";
import MenuBookIcon from "@mui/icons-material/MenuBook";
import RequestQuoteIcon from "@mui/icons-material/RequestQuote";
import ManageAccountsIcon from "@mui/icons-material/ManageAccounts";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import ShoppingCartCheckoutIcon from "@mui/icons-material/ShoppingCartCheckout";
import DashboardCustomizeIcon from "@mui/icons-material/DashboardCustomize";
import PlaylistAddCheckIcon from "@mui/icons-material/PlaylistAddCheck";
import AccountBalanceWalletIcon from "@mui/icons-material/AccountBalanceWallet";
import { Link, useLocation } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

const GROUPS = [
  {
    label: "Operación",
    items: [
      ["Panel ejecutivo", <DashboardIcon />, "/", "dashboard.view"],
      ["Programación del taller", <CalendarMonthIcon />, "/agenda", "receptions.view"],
      ["Recepción", <FactCheckIcon />, "/recepcion", "receptions.view"],
      ["Órdenes de trabajo", <AssignmentIcon />, "/ot", "work_orders.view"],
      ["Cotizaciones", <RequestQuoteIcon />, "/cotizaciones", "work_orders.view"],
    ],
  },
  {
    label: "Datos e inventario",
    items: [
      ["Clientes", <PeopleIcon />, "/clientes", "clients.view"],
      ["Vehículos", <DirectionsCarIcon />, "/vehiculos", "vehicles.view"],
      ["Inventario", <InventoryIcon />, "/inventario", "inventory.view"],
      ["Importar datos", <UploadFileIcon />, "/importacion", "inventory.view"],
    ],
  },
  {
    label: "Compras y finanzas",
    items: [
      ["Panel de compras", <DashboardCustomizeIcon />, "/compras", "inventory.view"],
      ["Solicitudes de compra", <PlaylistAddCheckIcon />, "/compras/solicitudes", "inventory.view"],
      ["Órdenes de compra", <ShoppingCartCheckoutIcon />, "/compras/ordenes", "inventory.view"],
      ["Proveedores", <LocalShippingIcon />, "/compras/proveedores", "inventory.view"],
      ["Cuentas por pagar", <AccountBalanceWalletIcon />, "/compras/cuentas-por-pagar", "inventory.view"],
      ["Programación de pagos", <EventAvailableIcon />, "/compras/programacion-pagos", "inventory.view"],
      ["Tesorería", <AccountBalanceIcon />, "/compras/tesoreria", "inventory.view"],
      ["Conciliación bancaria", <SyncAltIcon />, "/compras/conciliacion-bancaria", "inventory.view"],
      ["Conciliación de compras", <FactCheckIcon />, "/compras/conciliacion", "inventory.view"],
      ["Presupuesto", <SavingsIcon />, "/compras/presupuesto", "inventory.view"],
      ["Flujo de caja", <TimelineIcon />, "/compras/flujo-caja-proyectado", "inventory.view"],
      ["Contabilidad general", <MenuBookIcon />, "/compras/contabilidad", "inventory.view"],
      ["Reportes de compras", <AssessmentIcon />, "/compras/reportes", "inventory.view"],
    ],
  },
  {
    label: "Administración",
    items: [["Usuarios", <ManageAccountsIcon />, "/usuarios", "users.view"]],
  },
];

function selectedPath(pathname, route) {
  return route === "/" ? pathname === "/" : pathname === route || pathname.startsWith(route + "/");
}

export default function Sidebar({ mobileOpen, onMobileClose, desktop, drawerWidth = 260 }) {
  const location = useLocation();
  const { hasPermission } = useAuth();

  const content = (
    <Box component="nav" aria-label="Navegación principal" sx={{ height: "100%", display: "flex", flexDirection: "column" }}>
      <Toolbar sx={{ minHeight: "72px !important", px: 2.25, borderBottom: 1, borderColor: "divider" }}>
        <Box>
          <Typography variant="h6" sx={{ fontWeight: 900, letterSpacing: "-0.03em" }}>SGG</Typography>
          <Typography variant="caption" color="text.secondary">Confianza que mueve tu negocio</Typography>
        </Box>
      </Toolbar>

      <Box sx={{ flex: 1, overflowY: "auto", py: 1.25 }}>
        {GROUPS.map((group) => {
          const items = group.items.filter((item) => hasPermission(item[3]));
          if (!items.length) return null;

          return (
            <Box key={group.label} sx={{ mb: 1.25 }}>
              <Typography
                variant="overline"
                color="text.secondary"
                sx={{ display: "block", px: 2.25, pt: 0.75, pb: 0.5, fontSize: "0.67rem", fontWeight: 850, letterSpacing: "0.11em" }}
              >
                {group.label}
              </Typography>

              <List disablePadding sx={{ px: 1 }}>
                {items.map(([text, icon, route]) => {
                  const selected = selectedPath(location.pathname, route);
                  return (
                    <ListItemButton
                      key={route}
                      component={Link}
                      to={route}
                      selected={selected}
                      onClick={desktop ? undefined : onMobileClose}
                      sx={{
                        minHeight: 42,
                        mb: 0.25,
                        borderRadius: 1.5,
                        px: 1.25,
                        "&.Mui-selected": {
                          bgcolor: "primary.main",
                          color: "primary.contrastText",
                          "&:hover": { bgcolor: "primary.dark" },
                          "& .MuiListItemIcon-root": { color: "inherit" },
                        },
                      }}
                    >
                      <ListItemIcon sx={{ minWidth: 38, color: selected ? "inherit" : "text.secondary" }}>
                        {icon}
                      </ListItemIcon>
                      <ListItemText
                        primary={text}
                        primaryTypographyProps={{ noWrap: true, fontSize: "0.9rem", fontWeight: selected ? 750 : 550 }}
                      />
                    </ListItemButton>
                  );
                })}
              </List>
              <Divider sx={{ mt: 1.25, mx: 1.5 }} />
            </Box>
          );
        })}
      </Box>
    </Box>
  );

  return (
    <>
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={onMobileClose}
        ModalProps={{ keepMounted: true }}
        sx={{ display: { xs: "block", md: "none" }, "& .MuiDrawer-paper": { width: drawerWidth, boxSizing: "border-box" } }}
      >
        {content}
      </Drawer>

      <Drawer
        variant="permanent"
        open
        sx={{
          display: { xs: "none", md: "block" },
          width: drawerWidth,
          flexShrink: 0,
          "& .MuiDrawer-paper": { width: drawerWidth, boxSizing: "border-box", borderRight: 1, borderColor: "divider" },
        }}
      >
        {content}
      </Drawer>
    </>
  );
}
