import {
  Box,
  Stack,
  Typography,
} from "@mui/material";


export default function PageHeader({
  title,
  subtitle,
  eyebrow,
  actions,
}) {
  return (
    <Stack
      direction={{
        xs: "column",
        md: "row",
      }}
      justifyContent="space-between"
      alignItems={{
        xs: "stretch",
        md: "flex-start",
      }}
      gap={2}
      sx={{ mb: 3 }}
    >
      <Box sx={{ minWidth: 0 }}>
        {eyebrow && (
          <Typography
            variant="overline"
            color="primary.light"
            sx={{
              display: "block",
              mb: 0.25,
              fontWeight: 800,
              letterSpacing: "0.1em",
            }}
          >
            {eyebrow}
          </Typography>
        )}

        <Typography
          variant="h4"
          component="h1"
          sx={{
            fontSize: {
              xs: "1.65rem",
              md: "2rem",
            },
            lineHeight: 1.15,
          }}
        >
          {title}
        </Typography>

        {subtitle && (
          <Typography
            color="text.secondary"
            sx={{
              mt: 0.75,
              maxWidth: 780,
              lineHeight: 1.55,
            }}
          >
            {subtitle}
          </Typography>
        )}
      </Box>

      {actions && (
        <Stack
          direction="row"
          gap={1}
          flexWrap="wrap"
          sx={{
            flexShrink: 0,
            "& > *": {
              flex: {
                xs: "1 1 auto",
                sm: "0 0 auto",
              },
            },
          }}
        >
          {actions}
        </Stack>
      )}
    </Stack>
  );
}
