import axios from "axios";

const TOKEN_KEY = "sgg_access_token";
const RETURN_TO_KEY = "sgg_return_to";
const SESSION_REASON_KEY = "sgg_session_reason";

const api = axios.create({
  baseURL: import.meta.env.VITE_API_URL || (import.meta.env.PROD ? "/api" : "http://127.0.0.1:8000"),
  headers: { "Content-Type": "application/json" },
  timeout: 15000,
});

function isLoginRequest(config) {
  const url = String(config?.url || "");
  return url.includes("/auth/login");
}

function rememberCurrentRoute() {
  const currentRoute = `${window.location.pathname}${window.location.search}`;
  if (!currentRoute.startsWith("/login")) {
    sessionStorage.setItem(RETURN_TO_KEY, currentRoute);
  }
}

api.interceptors.request.use(
  (config) => {
    const token = localStorage.getItem(TOKEN_KEY);

    if (token) {
      config.headers = config.headers || {};
      config.headers.Authorization = `Bearer ${token}`;
    }

    return config;
  },
  (error) => Promise.reject(error),
);

api.interceptors.response.use(
  (response) => response,
  (error) => {
    const status = error.response?.status;
    const requestConfig = error.config;

    if (status === 401 && !isLoginRequest(requestConfig)) {
      rememberCurrentRoute();

      localStorage.removeItem(TOKEN_KEY);
      sessionStorage.setItem(
        SESSION_REASON_KEY,
        "Tu sesión expiró. Inicia sesión nuevamente.",
      );

      window.dispatchEvent(
        new CustomEvent("sgg:unauthorized", {
          detail: {
            reason: "expired",
            message: "Tu sesión expiró. Inicia sesión nuevamente.",
          },
        }),
      );
    }

    return Promise.reject(error);
  },
);

export function getApiErrorMessage(error, fallback = "No fue posible completar la operación.") {
  const status = error?.response?.status;
  const message =
    error?.response?.data?.error?.message
    || error?.response?.data?.detail
    || error?.message;

  if (message && typeof message === "string") {
    return message;
  }

  const statusMessages = {
    401: "Tu sesión expiró. Inicia sesión nuevamente.",
    403: "No tienes permisos para realizar esta acción.",
    404: "No se encontró el recurso solicitado.",
    409: "La operación produjo un conflicto de datos.",
    422: "Los datos enviados no son válidos.",
    500: "Ocurrió un error interno en el servidor.",
  };

  return statusMessages[status] || fallback;
}

export default api;
