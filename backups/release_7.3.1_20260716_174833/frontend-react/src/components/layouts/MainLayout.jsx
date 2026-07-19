import {
  useState,
} from "react";
import {
  Box,
  useMediaQuery,
} from "@mui/material";
import {
  useTheme,
} from "@mui/material/styles";
import {
  Outlet,
} from "react-router-dom";

import Navbar from "./Navbar";
import Sidebar from "./Sidebar";
import SkipLink from "../common/SkipLink";
import CommandPalette from "../../ux/CommandPalette";
import RouteExperienceTracker from "../../ux/RouteExperienceTracker";


export const DRAWER_WIDTH = 260;


export default function MainLayout() {
  const theme = useTheme();
  const desktop = useMediaQuery(
    theme.breakpoints.up("md"),
  );
  const [
    mobileMenuOpen,
    setMobileMenuOpen,
  ] = useState(false);

  return (
    <Box
      sx={{
        display: "flex",
        minHeight: "100vh",
        width: "100%",
      }}
    >
      <SkipLink targetId="sgg-main-content">
        Saltar al contenido principal
      </SkipLink>

      <RouteExperienceTracker />
      <CommandPalette />

      <Sidebar
        mobileOpen={mobileMenuOpen}
        onMobileClose={() =>
          setMobileMenuOpen(false)
        }
        desktop={desktop}
        drawerWidth={DRAWER_WIDTH}
      />

      <Box
        sx={{
          flexGrow: 1,
          minWidth: 0,
          width: {
            xs: "100%",
            md: `calc(100% - ${DRAWER_WIDTH}px)`,
          },
          ml: {
            xs: 0,
            md: `${DRAWER_WIDTH}px`,
          },
        }}
      >
        <Navbar
          onMenuClick={() =>
            setMobileMenuOpen(true)
          }
        />

        <Box
          id="sgg-main-content"
          component="main"
          tabIndex={-1}
          sx={{
            width: "100%",
            maxWidth: 1500,
            mx: "auto",
            px: {
              xs: 1.5,
              sm: 2.5,
              lg: 3,
            },
            py: {
              xs: 2,
              md: 3,
            },
            outline: "none",
          }}
        >
          <Outlet />
        </Box>
      </Box>
    </Box>
  );
}
