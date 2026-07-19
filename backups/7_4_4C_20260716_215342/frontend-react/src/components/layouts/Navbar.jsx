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
import {
  alpha,
} from "@mui/material/styles";

import {
  useAuth,
} from "../../context/AuthContext";
import {
  useUX,
} from "../../ux/UXContext";
import {
  userDisplayName,
  userRoleName,
} from "../../utils/displayValue";


export default function Navbar({
  onMenuClick,
}) {
  const {
    usuario,
    logout,
  } = useAuth();
  const {
    openCommandPalette,
  } = useUX();

  const userName = userDisplayName(usuario, "Usuario");
  const roleName = userRoleName(usuario, "SGG ERP");

  return (
    <AppBar
      position="sticky"
      color="transparent"
      elevation={0}
      sx={{
        top: 0,
        zIndex: (theme) =>
          theme.zIndex.drawer - 1,
        borderBottom: 1,
        borderColor: "divider",
        bgcolor: (theme) =>
          alpha(
            theme.palette.background
              .paper,
            0.9,
          ),
        backdropFilter: "blur(14px)",
      }}
    >
      <Toolbar
        sx={{
          minHeight: {
            xs: 64,
            md: 72,
          },
          gap: 1.5,
          px: {
            xs: 1.5,
            sm: 2.5,
            lg: 3,
          },
        }}
      >
        <IconButton
          edge="start"
          aria-label="Abrir menú principal"
          onClick={onMenuClick}
          sx={{
            display: {
              xs: "inline-flex",
              md: "none",
            },
          }}
        >
          <MenuIcon />
        </IconButton>

        <Box sx={{ flexGrow: 1 }}>
          <Typography
            variant="h6"
            sx={{
              fontWeight: 850,
              letterSpacing: "-0.02em",
              lineHeight: 1.1,
            }}
          >
            SGG ERP
          </Typography>

          <Typography
            variant="caption"
            color="text.secondary"
            sx={{
              display: {
                xs: "none",
                sm: "block",
              },
            }}
          >
            Gestión integral del taller
          </Typography>
        </Box>

        <Button
          variant="outlined"
          color="inherit"
          startIcon={<SearchIcon />}
          onClick={
            openCommandPalette
          }
          aria-label="Abrir centro de comandos"
          sx={{
            display: {
              xs: "none",
              md: "inline-flex",
            },
            minWidth: 210,
            justifyContent:
              "space-between",
            color: "text.secondary",
            borderColor: "divider",
          }}
          endIcon={
            <Chip
              size="small"
              variant="outlined"
              label="Ctrl K"
              sx={{
                ml: 1,
                height: 23,
              }}
            />
          }
        >
          Buscar en SGG
        </Button>

        <Tooltip title="Buscar en SGG">
          <IconButton
            aria-label="Abrir centro de comandos"
            onClick={
              openCommandPalette
            }
            sx={{
              display: {
                xs: "inline-flex",
                md: "none",
              },
            }}
          >
            <SearchIcon />
          </IconButton>
        </Tooltip>

        <Stack
          direction="row"
          gap={1.25}
         sx={{ alignItems: "center", }}>
          <Box
            sx={{
              display: {
                xs: "none",
                sm: "block",
              },
              textAlign: "right",
              maxWidth: 180,
            }}
          >
            <Typography
              variant="body2"
              noWrap
              sx={{ fontWeight: 750 }}
            >
              {userName}
            </Typography>

            <Typography
              variant="caption"
              color="text.secondary"
              noWrap
              sx={{
                display: "block",
              }}
            >
              {roleName}
            </Typography>
          </Box>

          <Avatar
            aria-label={`Usuario ${userName}`}
            sx={{
              width: 38,
              height: 38,
              bgcolor: "primary.main",
              fontWeight: 800,
            }}
          >
            {userName
              .charAt(0)
              .toUpperCase()}
          </Avatar>

          <Tooltip title="Cerrar sesión">
            <IconButton
              aria-label="Cerrar sesión"
              color="inherit"
              onClick={logout}
              sx={{
                display: {
                  xs: "inline-flex",
                  sm: "none",
                },
              }}
            >
              <LogoutIcon />
            </IconButton>
          </Tooltip>

          <Button
            color="inherit"
            startIcon={<LogoutIcon />}
            onClick={logout}
            sx={{
              display: {
                xs: "none",
                sm: "inline-flex",
              },
            }}
          >
            Salir
          </Button>
        </Stack>
      </Toolbar>
    </AppBar>
  );
}
