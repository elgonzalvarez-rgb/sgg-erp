import { Box, LinearProgress, Stack, Typography } from "@mui/material";
import { alpha } from "@mui/material/styles";
import logo from "../../assets/sgg-logo.png";

export default function SGGLoadingScreen({
  message = "Preparando SGG ERP...",
  fullScreen = true,
  compact = false,
}) {
  return (
    <Stack
      role="status"
      aria-live="polite"
      aria-label={message}
      sx={{
        position: fullScreen ? "fixed" : "relative",
        inset: fullScreen ? 0 : "auto",
        zIndex: fullScreen ? 9998 : "auto",
        minHeight: fullScreen ? "100vh" : compact ? 190 : 280,
        width: "100%",
        alignItems: "center",
        justifyContent: "center",
        gap: compact ? 1.5 : 2,
        px: 3,
        overflow: "hidden",
        bgcolor: (theme) => fullScreen ? alpha(theme.palette.background.default, 0.98) : "transparent",
        backgroundImage: fullScreen
          ? "radial-gradient(circle at 50% 42%, rgba(25,118,210,.16), transparent 34%), linear-gradient(145deg,#0b1421,#111f31)"
          : "none",
      }}
    >
      <Box
        sx={{
          position: "relative",
          width: compact ? 86 : 124,
          height: compact ? 86 : 124,
          display: "grid",
          placeItems: "center",
          borderRadius: "50%",
          bgcolor: "rgba(255,255,255,.97)",
          boxShadow: "0 20px 55px rgba(0,0,0,.32),0 0 0 8px rgba(79,163,255,.08)",
          animation: "sggPulse 1.8s ease-in-out infinite",
          "&::after": {
            content: '""', position: "absolute", inset: -10, borderRadius: "50%",
            border: "2px solid rgba(101,225,156,.28)", borderTopColor: "rgba(101,225,156,.95)",
            animation: "sggSpin 1.4s linear infinite",
          },
          "@keyframes sggSpin": { from: { transform: "rotate(0deg)" }, to: { transform: "rotate(360deg)" } },
          "@keyframes sggPulse": { "0%,100%": { transform: "scale(1)" }, "50%": { transform: "scale(1.025)" } },
          "@media (prefers-reduced-motion: reduce)": { animation: "none", "&::after": { animation: "none" } },
        }}
      >
        <Box component="img" src={logo} alt="SGG" sx={{ width: "82%", height: "82%", objectFit: "contain", borderRadius: "50%" }} />
      </Box>
      <Box sx={{ width: "100%", maxWidth: 340, textAlign: "center" }}>
        <Typography variant={compact ? "subtitle1" : "h6"} sx={{ fontWeight: 850 }}>{message}</Typography>
        <Typography variant="body2" color="text.secondary" sx={{ mt: .5 }}>Confianza que mueve tu negocio</Typography>
        <LinearProgress aria-hidden="true" sx={{ mt: 2, height: 4, borderRadius: 999, bgcolor: "rgba(255,255,255,.08)" }} />
      </Box>
    </Stack>
  );
}
