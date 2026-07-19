import { Alert } from "@mui/material";


export default function EmptyState({
  children,
  severity = "info",
}) {
  return (
    <Alert severity={severity}>
      {children}
    </Alert>
  );
}
