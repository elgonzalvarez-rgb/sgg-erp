import { Navigate, Outlet, useLocation } from "react-router-dom";
import { useAuth } from "../context/AuthContext";
import SGGLoadingScreen from "../components/common/SGGLoadingScreen";

export default function PrivateRoute() {
  const { autenticado, loading } = useAuth();
  const location = useLocation();
  if (loading) return <SGGLoadingScreen message="Validando tu sesión..." />;
  return autenticado ? <Outlet /> : <Navigate to="/login" replace state={{ from: location }} />;
}
