import { useEffect, useState } from "react";
import { Alert, Snackbar } from "@mui/material";

export default function ConnectivityStatus() {
  const [online, setOnline] = useState(() => navigator.onLine);
  const [restored, setRestored] = useState(false);

  useEffect(() => {
    const handleOnline = () => {
      setOnline(true);
      setRestored(true);
    };
    const handleOffline = () => {
      setOnline(false);
      setRestored(false);
    };
    window.addEventListener("online", handleOnline);
    window.addEventListener("offline", handleOffline);
    return () => {
      window.removeEventListener("online", handleOnline);
      window.removeEventListener("offline", handleOffline);
    };
  }, []);

  if (!online) {
    return (
      <Alert className="sgg-offline-banner" severity="warning" variant="filled">
        Sin conexión. Puedes consultar la interfaz, pero no se guardarán cambios hasta recuperar la red.
      </Alert>
    );
  }

  return (
    <Snackbar
      open={restored}
      autoHideDuration={3500}
      onClose={() => setRestored(false)}
      anchorOrigin={{ vertical: "top", horizontal: "center" }}
    >
      <Alert severity="success" variant="filled" onClose={() => setRestored(false)}>
        Conexión restablecida.
      </Alert>
    </Snackbar>
  );
}
