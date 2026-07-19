import { BottomNavigation, BottomNavigationAction, Paper } from "@mui/material";
import HomeIcon from "@mui/icons-material/Home";
import AssignmentIcon from "@mui/icons-material/Assignment";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import EventNoteIcon from "@mui/icons-material/EventNote";
import MoreHorizIcon from "@mui/icons-material/MoreHoriz";
import AddCircleIcon from "@mui/icons-material/AddCircle";
import HistoryIcon from "@mui/icons-material/History";
import { useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../../context/AuthContext";

const can = (usuario, permission) => !permission || usuario?.permissions?.includes(permission);

export default function MobileBottomNav() {
  const navigate = useNavigate();
  const location = useLocation();
  const { usuario } = useAuth();
  const items = usuario?.role?.code === "TECNICO" ? [
    { label: "Nueva", icon: <AddCircleIcon />, path: "/mi-trabajo/nueva" },
    { label: "Mi trabajo", icon: <AssignmentIcon />, path: "/mi-trabajo" },
    { label: "Historial", icon: <HistoryIcon />, path: "/mi-historial" },
  ] : [
    { label: "Inicio", icon: <HomeIcon />, path: "/" },
    { label: "Operación", icon: <AssignmentIcon />, path: "/operacion-integral", permission: "work_orders.view" },
    { label: "Recepción", icon: <DirectionsCarIcon />, path: "/recepcion", permission: "receptions.view" },
    { label: "Agenda", icon: <EventNoteIcon />, path: "/agenda", permission: "receptions.view" },
    { label: "Más", icon: <MoreHorizIcon />, path: "/mi-operacion" },
  ].filter((item) => can(usuario, item.permission));
  const current = items.findIndex((item) => item.path === "/"
    ? location.pathname === "/"
    : location.pathname.startsWith(item.path));

  return (
    <Paper className="sgg-mobile-bottom-nav" elevation={10}>
      <BottomNavigation
        showLabels
        value={current < 0 ? false : current}
        onChange={(_, index) => navigate(items[index].path)}
      >
        {items.map((item) => (
          <BottomNavigationAction key={item.path} label={item.label} icon={item.icon} />
        ))}
      </BottomNavigation>
    </Paper>
  );
}
