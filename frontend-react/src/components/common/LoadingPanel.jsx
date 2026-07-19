import {
  CircularProgress,
  Stack,
} from "@mui/material";


export default function LoadingPanel({
  minHeight = 260,
}) {
  return (
    <Stack
      sx={{
        minHeight,
        alignItems: "center",
        justifyContent: "center",
      }}
    >
      <CircularProgress />
    </Stack>
  );
}
