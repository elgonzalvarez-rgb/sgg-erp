import { useEffect, useState } from "react";
import {
  Alert,
  Box,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Grid,
  Stack,
  Typography,
} from "@mui/material";
import CheckCircleOutlinedIcon from "@mui/icons-material/CheckCircleOutlined";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import StorageIcon from "@mui/icons-material/Storage";
import ApiIcon from "@mui/icons-material/Api";

import { obtenerEstadoReleaseCandidate } from "../../api/releaseCandidateApi";

function StatusChip({ status }) {
  const ready = status === "ready" || status === "connected" || status === "online";
  return (
    <Chip
      size="small"
      icon={ready ? <CheckCircleOutlinedIcon /> : <WarningAmberIcon />}
      label={status}
      color={ready ? "success" : "warning"}
      variant="outlined"
    />
  );
}

export default function EstadoSistemaPage() {
  const [data, setData] = useState(null);
  const [error, setError] = useState("");

  useEffect(() => {
    obtenerEstadoReleaseCandidate()
      .then(setData)
      .catch(() => setError("No fue posible obtener el estado del sistema."));
  }, []);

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
          Estado del sistema
        </Typography>
        <Typography color="text.secondary">
          Diagnóstico de preparación para SGG ERP v1.0 RC.
        </Typography>
      </Box>

      {error && <Alert severity="error">{error}</Alert>}

      {data && (
        <>
          <Grid container spacing={2}>
            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center">
                    <StorageIcon />
                    <Box>
                      <Typography variant="body2" color="text.secondary">
                        Base de datos
                      </Typography>
                      <StatusChip status={data.database} />
                    </Box>
                  </Stack>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Stack direction="row" spacing={2} alignItems="center">
                    <ApiIcon />
                    <Box>
                      <Typography variant="body2" color="text.secondary">
                        API
                      </Typography>
                      <StatusChip status={data.api} />
                    </Box>
                  </Stack>
                </CardContent>
              </Card>
            </Grid>

            <Grid item xs={12} md={4}>
              <Card>
                <CardContent>
                  <Typography variant="body2" color="text.secondary">
                    Entorno
                  </Typography>
                  <Typography variant="h6">{data.environment}</Typography>
                  <Typography variant="caption">{data.release}</Typography>
                </CardContent>
              </Card>
            </Grid>
          </Grid>

          <Grid container spacing={2}>
            {data.components.map((component) => (
              <Grid item xs={12} md={6} lg={4} key={component.name}>
                <Card sx={{ height: "100%" }}>
                  <CardContent>
                    <Stack spacing={1}>
                      <Stack direction="row" justifyContent="space-between">
                        <Typography sx={{ fontWeight: 700 }}>
                          {component.name}
                        </Typography>
                        <StatusChip status={component.status} />
                      </Stack>
                      <Typography variant="body2" color="text.secondary">
                        {component.detail}
                      </Typography>
                    </Stack>
                  </CardContent>
                </Card>
              </Grid>
            ))}
          </Grid>

          {data.warnings?.length > 0 && (
            <Alert severity="warning">
              {data.warnings.join(" · ")}
            </Alert>
          )}
        </>
      )}
    </Stack>
  );
}
