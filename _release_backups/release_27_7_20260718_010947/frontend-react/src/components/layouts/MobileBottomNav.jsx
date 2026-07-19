import { BottomNavigation, BottomNavigationAction, Paper } from "@mui/material";
import HomeIcon from "@mui/icons-material/Home";
import AssignmentIcon from "@mui/icons-material/Assignment";
import QrCodeScannerIcon from "@mui/icons-material/QrCodeScanner";
import NotificationsIcon from "@mui/icons-material/Notifications";
import MoreHorizIcon from "@mui/icons-material/MoreHoriz";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

const can = (usuario, permission) => !permission || usuario?.permissions?.includes(permission);

export default function MobileBottomNav() {
  const navigate = useNavigate();
  const location = useLocation();
  const { usuario } = useAuth();
  const items = [
    { label: "Inicio", icon: <HomeIcon />, path: "/" },
    { label: "Mis tareas", icon: <AssignmentIcon />, path: "/operacion-integral", permission: "work_orders.view" },
    { label: "Escanear", icon: <QrCodeScannerIcon />, path: "/recepcion", permission: "receptions.view" },
    { label: "Alertas", icon: <NotificationsIcon />, path: "/notificaciones" },
    { label: "Más", icon: <MoreHorizIcon />, path: "/perfil" },
  ].filter(item => can(usuario, item.permission));
  const current = items.findIndex(item => item.path === "/" ? location.pathname === "/" : location.pathname.startsWith(item.path));
  return (
    <Paper className="sgg-mobile-bottom-nav" elevation={10}>
      <BottomNavigation showLabels value={current < 0 ? 0 : current} onChange={(_, index) => navigate(items[index].path)}>
        {items.map(item => <BottomNavigationAction key={item.path} label={item.label} icon={item.icon} />)}
      </BottomNavigation>
    </Paper>
  );
}
