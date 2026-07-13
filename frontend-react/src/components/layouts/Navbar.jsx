import { AppBar, Avatar, Box, Button, Toolbar, Typography } from "@mui/material";
import { useAuth } from "../../context/AuthContext";

export default function Navbar() {
  const { usuario, logout } = useAuth();

  return (
    <AppBar position="static" color="inherit" elevation={1}>
      <Toolbar>
        <Typography variant="h6" sx={{ flexGrow: 1 }}>SGG ERP</Typography>
        <Box display="flex" alignItems="center" gap={1.5}>
          <Box textAlign="right" sx={{ display: { xs: "none", sm: "block" } }}>
            <Typography variant="body2" fontWeight={700}>{usuario?.nombre}</Typography>
            <Typography variant="caption" color="text.secondary">{usuario?.rol}</Typography>
          </Box>
          <Avatar>{usuario?.nombre?.charAt(0)?.toUpperCase() || "U"}</Avatar>
          <Button color="inherit" onClick={logout}>Salir</Button>
        </Box>
      </Toolbar>
    </AppBar>
  );
}
