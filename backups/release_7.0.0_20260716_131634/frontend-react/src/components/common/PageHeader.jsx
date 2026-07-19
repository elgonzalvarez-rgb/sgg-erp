import {
  Box,
  Stack,
  Typography,
} from "@mui/material";


export default function PageHeader({
  title,
  subtitle,
  actions,
}) {
  return (
    <Stack
      direction={{
        xs: "column",
        md: "row",
      }}
      justifyContent="space-between"
      gap={2}
      sx={{ mb: 3 }}
    >
      <Box>
        <Typography
          variant="h4"
          sx={{ fontWeight: 700 }}
        >
          {title}
        </Typography>

        {subtitle && (
          <Typography color="text.secondary">
            {subtitle}
          </Typography>
        )}
      </Box>

      {actions && (
        <Stack
          direction="row"
          gap={1}
          flexWrap="wrap"
        >
          {actions}
        </Stack>
      )}
    </Stack>
  );
}
