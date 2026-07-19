import { useEffect, useState } from "react";
import { Alert, Button, Snackbar } from "@mui/material";

export default function PWAInstallPrompt() {
  const [prompt, setPrompt] = useState(null);
  const [open, setOpen] = useState(false);
  useEffect(() => {
    const handler = (event) => { event.preventDefault(); setPrompt(event); setOpen(true); };
    window.addEventListener("beforeinstallprompt", handler);
    return () => window.removeEventListener("beforeinstallprompt", handler);
  }, []);
  const install = async () => {
    if (!prompt) return;
    await prompt.prompt();
    await prompt.userChoice;
    setPrompt(null); setOpen(false);
  };
  return (
    <Snackbar open={open} anchorOrigin={{ vertical: "bottom", horizontal: "center" }}>
      <Alert severity="info" variant="filled" action={<Button color="inherit" size="small" onClick={install}>Instalar</Button>} onClose={() => setOpen(false)}>
        Instala SGG en este dispositivo para acceder como aplicación.
      </Alert>
    </Snackbar>
  );
}
