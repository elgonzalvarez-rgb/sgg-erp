import { useState } from "react";
import { Alert, Box, Button, Paper, Stack, TextField, Typography } from "@mui/material";
import { Navigate, useLocation, useNavigate } from "react-router-dom";
import { useAuth } from "../context/AuthContext";

export default function Login() {
  const { login, autenticado } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [correo, setCorreo] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState("");
  const [enviando, setEnviando] = useState(false);

  if (autenticado) return <Navigate to="/" replace />;

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setEnviando(true);
    try {
      await login(correo.trim(), password);
      navigate(location.state?.from?.pathname || "/", { replace: true });
    } catch (err) {
      setError(err.response?.data?.error?.message || err.response?.data?.detail || "No fue posible iniciar sesión");
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Box display="grid" sx={{ minHeight: "100vh",  placeItems: "center", p: 2, bgcolor: "background.default" }}>
      <Paper component="form" onSubmit={handleSubmit} elevation={8} sx={{ width: "100%", maxWidth: 440, p: 4 }}>
        <Stack spacing={2.5}>
          <Box>
            <Typography variant="h4" fontWeight={800}>SGG ERP</Typography>
            <Typography color="text.secondary">Gestión profesional de mantenimiento y flotas</Typography>
          </Box>
          {error && <Alert severity="error">{error}</Alert>}
          <TextField label="Correo" type="email" value={correo} onChange={(e) => setCorreo(e.target.value)} required autoFocus fullWidth />
          <TextField label="Contraseña" type="password" value={password} onChange={(e) => setPassword(e.target.value)} required fullWidth />
          <Button type="submit" variant="contained" size="large" disabled={enviando}>
            {enviando ? "Ingresando..." : "Ingresar"}
          </Button>
        </Stack>
      </Paper>
    </Box>
  );
}
