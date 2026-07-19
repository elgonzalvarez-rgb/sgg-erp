import { useEffect, useMemo, useState } from "react";
import {
  AppBar,
  Avatar,
  Box,
  Button,
  Chip,
  IconButton,
  Stack,
  Toolbar,
  Tooltip,
  Typography,
} from "@mui/material";
import LogoutIcon from "@mui/icons-material/Logout";
import MenuIcon from "@mui/icons-material/Menu";
import SearchIcon from "@mui/icons-material/Search";
import { alpha } from "@mui/material/styles";

import sggLogo from "../../assets/sgg-logo.png";
import { useAuth } from "../../context/AuthContext";
import SGGFullName from "../common/SGGFullName";
import { useUX } from "../../ux/UXContext";
import { userDisplayName, userRoleName } from "../../utils/displayValue";

export default function Navbar({ onMenuClick, height = 68 }) {
  const { usuario, logout } = useAuth();
  const [clock, setClock] = useState(new Date());
  useEffect(() => { const id = window.setInterval(() => setClock(new Date()), 30000); return () => window.clearInterval(id); }, []);
  const chileTime = useMemo(() => new Intl.DateTimeFormat("es-CL", {
    timeZone: "America/Santiago",
    day: "2-digit",
    month: "2-digit",
    year: "2-digit",
    hour: "2-digit",
    minute: "2-digit",
    hour12: false,
  }).format(clock).replace(",", " ·"), [clock]);
  const chileDate = useMemo(() => new Intl.DateTimeFormat("es-CL", { timeZone: "America/Santiago", dateStyle: "full", timeStyle: "short" }).format(clock), [clock]);
  const { openCommandPalette } = useUX();

  const userName = userDisplayName(usuario, "Usuario");
  const roleName = userRoleName(usuario, "Administrador");

  return (
    <AppBar
      position="sticky"
      color="transparent"
      elevation={0}
      sx={{
        top: 0,
        zIndex: (theme) => theme.zIndex.drawer + 2,
        borderBottom: 1,
        borderColor: "divider",
        background: (theme) => `linear-gradient(90deg, ${alpha(theme.palette.background.paper, 0.98)} 0%, ${alpha(theme.palette.primary.dark, 0.18)} 100%)`,
        backdropFilter: "blur(16px)",
      }}
    >
      <Toolbar
        disableGutters
        sx={{
          minHeight: `${height}px !important`,
          height,
          px: { xs: 1.25, sm: 2, lg: 2.5 },
          gap: { xs: 1, sm: 1.5 },
        }}
      >
        <IconButton
          aria-label="Abrir menú principal"
          onClick={onMenuClick}
          sx={{ display: { xs: "inline-flex", md: "none" } }}
        >
          <MenuIcon />
        </IconButton>

        <Stack
          direction="row"
          spacing={1.25}
          sx={{ alignItems: "center", minWidth: { xs: 0, md: 300 }, flexShrink: 0 }}
        >
          <Box
            component="img"
            src={sggLogo}
            alt="Logo SGG"
            sx={{
              width: { xs: 42, sm: 48 },
              height: { xs: 42, sm: 48 },
              objectFit: "cover",
              borderRadius: "50%",
              border: "2px solid",
              borderColor: "primary.main",
              flexShrink: 0,
            }}
          />

          <Box sx={{ minWidth: 0 }}>
            <Typography
              variant="subtitle1"
              noWrap
              sx={{ fontWeight: 900, letterSpacing: "-0.025em", lineHeight: 1.1 }}
            >
              SGG ERP
            </Typography>
            <Typography
              variant="caption"
              noWrap
              color="text.secondary"
              sx={{ display: { xs: "none", sm: "block" }, lineHeight: 1.15 }}
            >
              <SGGFullName />
            </Typography>
          </Box>
        </Stack>

        <Box sx={{ flex: 1 }} />

        <Button
          variant="outlined"
          color="inherit"
          startIcon={<SearchIcon />}
          onClick={openCommandPalette}
          aria-label="Abrir centro de comandos"
          endIcon={<Chip size="small" variant="outlined" label="Ctrl K" sx={{ height: 23 }} />}
          sx={{
            display: { xs: "none", md: "inline-flex" },
            minWidth: 250,
            justifyContent: "space-between",
            color: "text.secondary",
            borderColor: "divider",
            mr: { md: 1, lg: 2 },
          }}
        >
          Buscar en SGG
        </Button>

        <Tooltip title="Buscar en SGG">
          <IconButton
            aria-label="Abrir centro de comandos"
            onClick={openCommandPalette}
            sx={{ display: { xs: "inline-flex", md: "none" } }}
          >
            <SearchIcon />
          </IconButton>
        </Tooltip>

        <Tooltip title={`${chileDate} · America/Santiago`}>
          <Chip label={chileTime} variant="outlined" size="small" sx={{ display: { xs: "none", md: "inline-flex" }, fontWeight: 800, mr: 1 }} />
        </Tooltip>

        <Box
          sx={{
            height: 34,
            width: "1px",
            bgcolor: "divider",
            display: { xs: "none", sm: "block" },
            mx: 0.25,
          }}
        />

        <Stack direction="row" spacing={1} sx={{ alignItems: "center", minWidth: 0 }}>
          <Avatar
            aria-label={`Usuario ${userName}`}
            sx={{ width: 36, height: 36, background: "linear-gradient(135deg, #39cf6b 0%, #0f5d32 100%)", fontWeight: 800 }}
          >
            {userName.charAt(0).toUpperCase()}
          </Avatar>

          <Box sx={{ display: { xs: "none", sm: "block" }, minWidth: 0, maxWidth: 150 }}>
            <Typography variant="body2" noWrap sx={{ fontWeight: 800, lineHeight: 1.1 }}>
              {userName}
            </Typography>
            <Typography variant="caption" color="text.secondary" noWrap sx={{ display: "block" }}>
              {roleName}
            </Typography>
          </Box>

          <Tooltip title="Cerrar sesión">
            <IconButton aria-label="Cerrar sesión" color="inherit" onClick={logout}>
              <LogoutIcon fontSize="small" />
            </IconButton>
          </Tooltip>
        </Stack>
      </Toolbar>
    </AppBar>
  );
}
