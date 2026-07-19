import { useState } from "react";
import { Box, useMediaQuery } from "@mui/material";
import { useTheme } from "@mui/material/styles";
import { Outlet } from "react-router-dom";

import Navbar from "./Navbar";
import Sidebar from "./Sidebar";
import SkipLink from "../common/SkipLink";
import CommandPalette from "../../ux/CommandPalette";
import MobileBottomNav from "./MobileBottomNav";
import PWAInstallPrompt from "../../pwa/PWAInstallPrompt";


export const DRAWER_WIDTH = 236;
export const TOPBAR_HEIGHT = 68;

export default function MainLayout() {
  const theme = useTheme();
  const desktop = useMediaQuery(theme.breakpoints.up("md"));
  const [mobileMenuOpen, setMobileMenuOpen] = useState(false);

  return (
    <Box sx={{ minHeight: "100vh", width: "100%", bgcolor: "background.default" }}>
      <SkipLink targetId="sgg-main-content">Saltar al contenido principal</SkipLink>
      <CommandPalette />
      <PWAInstallPrompt />

      <Navbar
        height={TOPBAR_HEIGHT}
        onMenuClick={() => setMobileMenuOpen(true)}
      />

      <Box sx={{ display: "flex", minHeight: `calc(100vh - ${TOPBAR_HEIGHT}px)` }}>
        <Sidebar
          mobileOpen={mobileMenuOpen}
          onMobileClose={() => setMobileMenuOpen(false)}
          desktop={desktop}
          drawerWidth={DRAWER_WIDTH}
          topOffset={TOPBAR_HEIGHT}
        />

        <Box
          id="sgg-main-content"
          component="main"
          tabIndex={-1}
          sx={{
            flex: "1 1 auto",
            minWidth: 0,
            width: { xs: "100%", md: `calc(100% - ${DRAWER_WIDTH}px)` },
            maxWidth: 1760,
            mx: "auto",
            px: { xs: 1.25, sm: 2, lg: 2.5, xl: 3 },
            py: { xs: 2, md: 2.5 },
            outline: "none",
          }}
        >
          <Outlet />
        </Box>
      </Box>
    <MobileBottomNav />
      </Box>
  );
}
