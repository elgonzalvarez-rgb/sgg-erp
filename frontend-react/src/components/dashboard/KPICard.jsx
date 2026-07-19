import { Box, Card, CardContent, Stack, Typography } from "@mui/material";
import { alpha } from "@mui/material/styles";

export default function KPICard({ title, value, helper, icon, tone = "primary" }) {
  return (
    <Card sx={{ height: "100%", position: "relative", overflow: "hidden" }}>
      <CardContent>
        <Stack direction="row" gap={2} sx={{ justifyContent: "space-between", alignItems: "flex-start", }}>
          <Box sx={{ minWidth: 0 }}>
            <Typography variant="body2" color="text.secondary" sx={{ fontWeight: 700 }}>{title}</Typography>
            <Typography variant="h4" sx={{ mt: 0.5, fontWeight: 900, lineHeight: 1.1, overflowWrap: "anywhere" }}>{value}</Typography>
            {helper && <Typography variant="caption" color="text.secondary" sx={{ display: "block", mt: 0.75 }}>{helper}</Typography>}
          </Box>
          <Box
            aria-hidden="true"
            sx={{
              width: 46,
              height: 46,
              borderRadius: 2,
              display: "grid",
              placeItems: "center",
              flexShrink: 0,
              color: `${tone}.main`,
              bgcolor: (theme) => alpha(theme.palette[tone]?.main || theme.palette.primary.main, 0.13),
            }}
          >
            {icon}
          </Box>
        </Stack>
      </CardContent>
    </Card>
  );
}
