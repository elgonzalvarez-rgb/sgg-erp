import {
  Drawer, Toolbar, List, ListItemButton, ListItemIcon, ListItemText,
} from "@mui/material";
import DashboardIcon from "@mui/icons-material/Dashboard";
import AssignmentIcon from "@mui/icons-material/Assignment";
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

const drawerWidth = 260;

const MENU = [
  { texto: "Panel", icon: <DashboardIcon />, ruta: "/", permission: "dashboard.view" },
  { texto: "Recepción", icon: <FactCheckIcon />, ruta: "/recepcion", permission: "receptions.view" },
  { texto: "Órdenes", icon: <AssignmentIcon />, ruta: "/ot", permission: "work_orders.view" },
  { texto: "Cotizaciones", icon: <RequestQuoteIcon />, ruta: "/cotizaciones", permission: "work_orders.view" },
  { texto: "Clientes", icon: <PeopleIcon />, ruta: "/clientes", permission: "clients.view" },
  { texto: "Vehículos", icon: <DirectionsCarIcon />, ruta: "/vehiculos", permission: "vehicles.view" },
  { texto: "Inventario", icon: <InventoryIcon />, ruta: "/inventario", permission: "inventory.view" },
  { texto: "Importar datos", icon: <UploadFileIcon />, ruta: "/importacion", permission: "inventory.view" },
  { texto: "Dashboard Compras", icon: <DashboardCustomizeIcon />, ruta: "/compras", permission: "inventory.view" },
  { texto: "Solicitudes de compra", icon: <PlaylistAddCheckIcon />, ruta: "/compras/solicitudes", permission: "inventory.view" },
  { texto: "Cuentas por pagar", icon: <AccountBalanceWalletIcon />, ruta: "/compras/cuentas-por-pagar", permission: "inventory.view" },
  { texto: "Conciliación de compras", icon: <FactCheckIcon />, ruta: "/compras/conciliacion", permission: "inventory.view" },
  { texto: "Programación de pagos", icon: <EventAvailableIcon />, ruta: "/compras/programacion-pagos", permission: "inventory.view" },
  { texto: "Tesorería", icon: <AccountBalanceIcon />, ruta: "/compras/tesoreria", permission: "inventory.view" },
  { texto: "Conciliación bancaria", icon: <SyncAltIcon />, ruta: "/compras/conciliacion-bancaria", permission: "inventory.view" },
  { texto: "Reportes de compras", icon: <AssessmentIcon />, ruta: "/compras/reportes", permission: "inventory.view" },
  { texto: "Presupuesto de compras", icon: <SavingsIcon />, ruta: "/compras/presupuesto", permission: "inventory.view" },
  { texto: "Flujo de caja proyectado", icon: <TimelineIcon />, ruta: "/compras/flujo-caja-proyectado", permission: "inventory.view" },
  { texto: "Contabilidad general", icon: <MenuBookIcon />, ruta: "/compras/contabilidad", permission: "inventory.view" },
  { texto: "Proveedores", icon: <LocalShippingIcon />, ruta: "/compras/proveedores", permission: "inventory.view" },
  { texto: "Órdenes de compra", icon: <ShoppingCartCheckoutIcon />, ruta: "/compras/ordenes", permission: "inventory.view" },
  { texto: "Usuarios", icon: <ManageAccountsIcon />, ruta: "/usuarios", permission: "users.view" },
];

export default function Sidebar() {
  const location = useLocation();
  const { hasPermission } = useAuth();
  const menu = MENU.filter((item) => hasPermission(item.permission));

  return (
    <Drawer variant="permanent" sx={{ width: drawerWidth, flexShrink: 0, "& .MuiDrawer-paper": { width: drawerWidth, boxSizing: "border-box" } }}>
      <Toolbar />
      <List>
        {menu.map((item) => (
          <ListItemButton key={item.texto} component={Link} to={item.ruta} selected={location.pathname === item.ruta}>
            <ListItemIcon>{item.icon}</ListItemIcon>
            <ListItemText primary={item.texto} />
          </ListItemButton>
        ))}
      </List>
    </Drawer>
  );
}
