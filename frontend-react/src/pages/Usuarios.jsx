import { Alert, Box, Paper, Typography } from "@mui/material";

export default function Usuarios() {
  return (
    <Box>
      <Typography variant="h4" gutterBottom>Usuarios y accesos</Typography>
      <Paper sx={{ p: 3 }}>
        <Alert severity="info">
          La seguridad RBAC está activa. La administración visual completa de usuarios se entregará en el Sprint 3.
        </Alert>
      </Paper>
    </Box>
  );
}
