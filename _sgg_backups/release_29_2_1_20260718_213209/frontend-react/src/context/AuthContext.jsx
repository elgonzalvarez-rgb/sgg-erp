import {
  createContext,
  useCallback,
  useContext,
  useEffect,
  useMemo,
  useState,
} from "react";

import { cerrarSesionServidor, iniciarSesion, obtenerUsuarioActual } from "../api/authApi";

const AuthContext = createContext(null);

const TOKEN_KEY = "sgg_access_token";
const RETURN_TO_KEY = "sgg_return_to";
const SESSION_REASON_KEY = "sgg_session_reason";

export function AuthProvider({ children }) {
  const [usuario, setUsuario] = useState(null);
  const [loading, setLoading] = useState(true);
  const [sessionMessage, setSessionMessage] = useState(
    () => sessionStorage.getItem(SESSION_REASON_KEY) || "",
  );

  const clearSession = useCallback(() => {
    localStorage.removeItem(TOKEN_KEY);
    setUsuario(null);
  }, []);

  const logout = useCallback(
    ({ redirect = false, message = "" } = {}) => {
      cerrarSesionServidor().catch(() => {});
      clearSession();

      if (message) {
        sessionStorage.setItem(SESSION_REASON_KEY, message);
        setSessionMessage(message);
      }

      if (redirect && !window.location.pathname.startsWith("/login")) {
        window.location.replace("/login");
      }
    },
    [clearSession],
  );

  const cargarSesion = useCallback(async () => {
    const token = localStorage.getItem(TOKEN_KEY);

    if (!token) {
      setLoading(false);
      return;
    }

    try {
      const currentUser = await obtenerUsuarioActual();
      setUsuario(currentUser);
    } catch (error) {
      const isUnauthorized = error?.response?.status === 401;

      logout({
        redirect: isUnauthorized,
        message: isUnauthorized
          ? "Tu sesión expiró. Inicia sesión nuevamente."
          : "",
      });
    } finally {
      setLoading(false);
    }
  }, [logout]);

  useEffect(() => {
    cargarSesion();
  }, [cargarSesion]);

  useEffect(() => {
    const handleUnauthorized = (event) => {
      logout({
        redirect: true,
        message:
          event?.detail?.message
          || "Tu sesión expiró. Inicia sesión nuevamente.",
      });
    };

    window.addEventListener("sgg:unauthorized", handleUnauthorized);

    return () => {
      window.removeEventListener("sgg:unauthorized", handleUnauthorized);
    };
  }, [logout]);

  const login = useCallback(async (correo, password) => {
    const data = await iniciarSesion({ correo, password });

    localStorage.setItem(TOKEN_KEY, data.access_token);
    sessionStorage.removeItem(SESSION_REASON_KEY);

    setSessionMessage("");
    setUsuario(data.usuario);

    return {
      usuario: data.usuario,
      returnTo: sessionStorage.getItem(RETURN_TO_KEY) || "/",
    };
  }, []);

  const consumeReturnTo = useCallback(() => {
    const returnTo = sessionStorage.getItem(RETURN_TO_KEY) || "/";
    sessionStorage.removeItem(RETURN_TO_KEY);
    return returnTo;
  }, []);

  const clearSessionMessage = useCallback(() => {
    sessionStorage.removeItem(SESSION_REASON_KEY);
    setSessionMessage("");
  }, []);

  const hasPermission = useCallback(
    (permission) => Boolean(usuario?.permissions?.includes(permission)),
    [usuario],
  );

  const value = useMemo(
    () => ({
      usuario,
      loading,
      autenticado: Boolean(usuario),
      sessionMessage,
      login,
      logout,
      hasPermission,
      consumeReturnTo,
      clearSessionMessage,
    }),
    [
      usuario,
      loading,
      sessionMessage,
      login,
      logout,
      hasPermission,
      consumeReturnTo,
      clearSessionMessage,
    ],
  );

  return (
    <AuthContext.Provider value={value}>
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = useContext(AuthContext);

  if (!context) {
    throw new Error("useAuth debe usarse dentro de AuthProvider");
  }

  return context;
}
