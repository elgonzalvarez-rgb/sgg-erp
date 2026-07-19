import React from "react";
import ReactDOM from "react-dom/client";
import { QueryClient, QueryClientProvider } from "@tanstack/react-query";
import { CssBaseline, ThemeProvider } from "@mui/material";
import App from "./App";
import AppErrorBoundary from "./components/common/AppErrorBoundary";
import { AuthProvider } from "./context/AuthContext";
import { UXProvider } from "./ux/UXContext";
import theme from "./theme/theme";
import "./index.css";
import "./styles/accessibility.css";
import "./styles/experience.css";
import "./styles/pwa.css";
import { registerSGGPWA } from "./pwa/registerPWA";


registerSGGPWA();

const queryClient = new QueryClient({
  defaultOptions: { queries: { retry: 1, refetchOnWindowFocus: false } },
});

const rootElement = document.getElementById("root");

// Evita que traductores/extensiones modifiquen los nodos que React administra.
// Las alteraciones externas del DOM provocan errores removeChild durante el render.
rootElement.setAttribute("translate", "no");
rootElement.classList.add("notranslate");

ReactDOM.createRoot(rootElement).render(
  <React.StrictMode>
    <QueryClientProvider client={queryClient}>
      <ThemeProvider theme={theme}>
        <CssBaseline />
        <AuthProvider>
          <UXProvider>
            <AppErrorBoundary>
              <App />
            </AppErrorBoundary>
          </UXProvider>
        </AuthProvider>
      </ThemeProvider>
    </QueryClientProvider>
  </React.StrictMode>,
);
