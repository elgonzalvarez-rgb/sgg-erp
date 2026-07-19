import { useEffect, useMemo, useState } from "react";
import { Alert, Button, Snackbar } from "@mui/material";

const DISMISS_KEY = "sgg-pwa-install-dismissed-at";
const DISMISS_DAYS = 7;

function isStandalone() {
  return window.matchMedia("(display-mode: standalone)").matches || window.navigator.standalone === true;
}

function recentlyDismissed() {
  const value = Number(localStorage.getItem(DISMISS_KEY) || 0);
  return value > 0 && Date.now() - value < DISMISS_DAYS * 24 * 60 * 60 * 1000;
}

export default function PWAInstallPrompt() {
  const [prompt, setPrompt] = useState(null);
  const [open, setOpen] = useState(false);
  const [iosHelp, setIosHelp] = useState(false);
  const isIOS = useMemo(() => /iphone|ipad|ipod/i.test(navigator.userAgent), []);

  useEffect(() => {
    if (isStandalone() || recentlyDismissed()) return undefined;

    const handler = (event) => {
      event.preventDefault();
      setPrompt(event);
      setOpen(true);
    };
    window.addEventListener("beforeinstallprompt", handler);

    if (isIOS) {
      const timer = window.setTimeout(() => {
        setIosHelp(true);
        setOpen(true);
      }, 2500);
      return () => {
        window.clearTimeout(timer);
        window.removeEventListener("beforeinstallprompt", handler);
      };
    }

    return () => window.removeEventListener("beforeinstallprompt", handler);
  }, [isIOS]);

  const dismiss = () => {
    localStorage.setItem(DISMISS_KEY, String(Date.now()));
    setOpen(false);
  };

  const install = async () => {
    if (!prompt) return;
    await prompt.prompt();
    await prompt.userChoice;
    setPrompt(null);
    setOpen(false);
  };

  if (!prompt && !iosHelp) return null;

  return (
    <Snackbar open={open} anchorOrigin={{ vertical: "bottom", horizontal: "center" }}>
      <Alert
        severity="info"
        variant="filled"
        onClose={dismiss}
        action={prompt ? <Button color="inherit" size="small" onClick={install}>Instalar</Button> : undefined}
      >
        {iosHelp
          ? "Para instalar SGG: abre Compartir en Safari y selecciona ‘Agregar a inicio’."
          : "Instala SGG en este dispositivo para usarlo como aplicación."}
      </Alert>
    </Snackbar>
  );
}
