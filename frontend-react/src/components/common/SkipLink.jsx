import { Box } from "@mui/material";

export default function SkipLink({ targetId, children }) {
  function goToContent(event) {
    event.preventDefault();
    const target = document.getElementById(targetId);
    target?.focus();
    target?.scrollIntoView({ block: "start" });
  }

  return (
    <Box
      component="a"
      href={`#${targetId}`}
      onClick={goToContent}
      sx={{
        position: "fixed",
        zIndex: 9999,
        top: 8,
        left: 8,
        px: 2,
        py: 1,
        borderRadius: 1.5,
        bgcolor: "primary.main",
        color: "primary.contrastText",
        fontWeight: 800,
        textDecoration: "none",
        transform: "translateY(-160%)",
        transition: "transform 120ms ease",
        "&:focus": {
          transform: "translateY(0)",
          outline: "3px solid",
          outlineColor: "secondary.main",
          outlineOffset: 2,
        },
      }}
    >
      {children}
    </Box>
  );
}
