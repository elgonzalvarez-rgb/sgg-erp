import { Navigate, Outlet } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

const LEADERSHIP_ROLES = new Set(["ADMIN", "SUPERVISOR"]);

export function isLeadershipUser(usuario) {
  return LEADERSHIP_ROLES.has(usuario?.role?.code);
}

export default function LeadershipRoute() {
  const { usuario } = useAuth();
  return isLeadershipUser(usuario)
    ? <Outlet />
    : <Navigate to="/mi-operacion" replace />;
}
