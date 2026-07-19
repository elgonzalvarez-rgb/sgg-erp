import { Button, Stack, Typography } from "@mui/material";
import { Link } from "react-router-dom";

export default function NotFound() {
  return (
    <Stack minHeight="60vh" alignItems="center" justifyContent="center" spacing={2}>
      <Typography variant="h1" fontWeight={800}>404</Typography>
      <Typography variant="h5">Página no encontrada</Typography>
      <Button component={Link} to="/" variant="contained">Volver al inicio</Button>
    </Stack>
  );
}
