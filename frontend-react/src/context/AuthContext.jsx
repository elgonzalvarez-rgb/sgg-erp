import { createContext, useCallback, useContext, useEffect, useMemo, useState } from "react";
import { iniciarSesion, obtenerUsuarioActual } from "../api/authApi";

const AuthContext = createContext(null);
const TOKEN_KEY = "sgg_access_token";

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null);
  const [loading, setLoading] = useState(true);

  const logout = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setUsuario(null);
  }, []);

  const cargarSesion = useCallback(async () => {
    const token = localStorage.getItem(TOKEN_KEY);
    if (!token) { setLoading(false); return; }
    try { setUsuario(await obtenerUsuarioActual()); }
    catch { logout(); }
    finally { setLoading(false); }
  }, [logout]);

  useEffect(() => {
    cargarSesion();
    window.addEventListener("sgg:unauthorized", logout);
    return () => window.removeEventListener("sgg:unauthorized", logout);
  }, [cargarSesion, logout]);

  const login = useCallback(async (correo, password) => {
    const data = await iniciarSesion({ correo, password });
    localStorage.setItem(TOKEN_KEY, data.access_token);
    setUsuario(data.usuario);
    return data.usuario;
  }, []);

  const hasPermission = useCallback(
    (permission) => Boolean(usuario?.permissions?.includes(permission)),
    [usuario],
  );

  const value = useMemo(() => ({
    usuario, loading, autenticado: Boolean(usuario), login, logout, hasPermission,
  }), [usuario, loading, login, logout, hasPermission]);

  return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuth() {
  const context = useContext(AuthContext);
  if (!context) throw new Error("useAuth debe usarse dentro de AuthProvider");
  return context;
}
