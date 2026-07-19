import { useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Grid,
  List,
  ListItem,
  ListItemText,
  Stack,
  Typography,
} from "@mui/material";
import CheckCircleOutlinedIcon from "@mui/icons-material/CheckCircleOutlined";
import ErrorOutlinedIcon from "@mui/icons-material/ErrorOutlined";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import { obtenerSaludSistema } from "../../api/systemHealthApi";

function statusProps(status) {
  if (status === "ok") {
    return { color: "success", icon: <CheckCircleOutlinedIcon />, label: "OK" };
  }
  if (status === "error") {
    return { color: "error", icon: <ErrorOutlinedIcon />, label: "Error" };
  }
  return { color: "warning", icon: <WarningAmberIcon />, label: "Advertencia" };
}

export default function SaludSistemaPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    obtenerSaludSistema()
      .then(setData)
      .catch(() => setError("No fue posible consultar la salud del sistema."));
  }, []);

  const totals = useMemo(() => {
    const checks = data?.checks || [];
    return {
      ok: checks.filter((item) => item.status === "ok").length,
      warning: checks.filter((item) => item.status === "warning").length,
      error: checks.filter((item) => item.status === "error").length,
    };
  }, [data]);

  if (!data && !error) {
    return (
      <Stack alignItems="center" justifyContent="center" sx={{ minHeight: 320 }}>
        <CircularProgress />
      </Stack>
    );
  }

  return (
    <Stack spacing={3}>
      <Box>
        <Typography variant="h4" sx={{ fontWeight: 700 }}>
          Salud del sistema
        </Typography>
        <Typography color="text.secondary">
          Diagnóstico de backend, PostgreSQL y compatibilidad de estructura.
        </Typography>
      </Box>

      {error && <Alert severity="error">{error}</Alert>}

      {data && (
        <>
          <Grid container spacing={2}>
            <Grid item xs={12} sm={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary">Controles OK</Typography>
                  <Typography variant="h4">{totals.ok}</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary">Advertencias</Typography>
                  <Typography variant="h4">{totals.warning}</Typography>
                </CardContent>
              </Card>
            </Grid>
            <Grid item xs={12} sm={4}>
              <Card>
                <CardContent>
                  <Typography color="text.secondary">Errores</Typography>
                  <Typography variant="h4">{totals.error}</Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          <Stack spacing={1.5}>
            {data.checks.map((item) => {
              const props = statusProps(item.status);
              return (
                <Card key={item.key}>
                  <CardContent>
                    <Stack
                      direction={{ xs: "column", sm: "row" }}
                      justifyContent="space-between"
                      spacing={2}
                    >
                      <Box>
                        <Typography sx={{ fontWeight: 700 }}>
                          {item.key}
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                          {item.detail}
                        </Typography>
                      </Box>
                      <Chip
                        icon={props.icon}
                        color={props.color}
                        label={props.label}
                        variant="outlined"
                      />
                    </Stack>
                  </CardContent>
                </Card>
              );
            })}
          </Stack>

          {data.recommendations?.length > 0 && (
            <Alert severity="warning">
              <Typography sx={{ fontWeight: 700 }}>Recomendaciones</Typography>
              <List dense disablePadding>
                {data.recommendations.map((item) => (
                  <ListItem key={item} disableGutters>
                    <ListItemText primary={item} />
                  </ListItem>
                ))}
              </List>
            </Alert>
          )}
        </>
      )}
    </Stack>
  );
}
