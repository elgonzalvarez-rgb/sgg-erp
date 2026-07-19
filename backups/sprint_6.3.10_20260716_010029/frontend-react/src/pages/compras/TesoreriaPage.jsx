import {
  useCallback,
  useEffect,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  CircularProgress,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";

import CashFlowTable from "../../components/compras/treasury/CashFlowTable";
import SupplierExposureTable from "../../components/compras/treasury/SupplierExposureTable";
import TreasurySummaryCards from "../../components/compras/treasury/TreasurySummaryCards";
import {
  errorMessage,
} from "../../components/compras/treasury/utils";
import {
  obtenerDashboardTesoreria,
} from "../../services/purchasingApi";


export default function TesoreriaPage() {
  const [days, setDays] = useState(30);
  const [data, setData] = useState(null);
  const [loading, setLoading] =
    useState(true);
  const [error, setError] =
    useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      setData(
        await obtenerDashboardTesoreria({
          days,
        }),
      );
    } catch (requestError) {
      setError(
        errorMessage(requestError),
      );
    } finally {
      setLoading(false);
    }
  }, [days]);

  useEffect(() => {
    load();
  }, [load]);

  return (
    <Box>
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
            Tesorería
          </Typography>

          <Typography color="text.secondary">
            Proyección de pagos,
            vencimientos y exposición
            por proveedor.
          </Typography>
        </Box>

        <Stack direction="row" gap={1}>
          <FormControl
            size="small"
            sx={{ minWidth: 150 }}
          >
            <InputLabel>
              Horizonte
            </InputLabel>

            <Select
              label="Horizonte"
              value={days}
              onChange={(event) =>
                setDays(
                  Number(
                    event.target.value,
                  ),
                )
              }
            >
              <MenuItem value={7}>
                7 días
              </MenuItem>
              <MenuItem value={30}>
                30 días
              </MenuItem>
              <MenuItem value={60}>
                60 días
              </MenuItem>
              <MenuItem value={90}>
                90 días
              </MenuItem>
            </Select>
          </FormControl>

          <Button
            variant="outlined"
            startIcon={<RefreshIcon />}
            onClick={load}
          >
            Actualizar
          </Button>
        </Stack>
      </Stack>

      {error && (
        <Alert
          severity="error"
          sx={{ mb: 2 }}
        >
          {error}
        </Alert>
      )}

      <TreasurySummaryCards
        summary={data?.resumen}
      />

      {loading ? (
        <Stack
          sx={{
            minHeight: 300,
            alignItems: "center",
            justifyContent: "center",
          }}
        >
          <CircularProgress />
        </Stack>
      ) : (
        <Stack sx={{ gap: 3 }}>
          <Card>
            <CardContent>
              <Typography
                variant="h6"
                sx={{ mb: 2 }}
              >
                Flujo diario proyectado
              </Typography>

              <CashFlowTable
                rows={
                  Array.isArray(
                    data?.flujo_diario,
                  )
                    ? data.flujo_diario
                    : []
                }
              />
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Typography
                variant="h6"
                sx={{ mb: 2 }}
              >
                Exposición por proveedor
              </Typography>

              <SupplierExposureTable
                rows={
                  Array.isArray(
                    data
                      ?.exposicion_proveedores,
                  )
                    ? data
                        .exposicion_proveedores
                    : []
                }
              />
            </CardContent>
          </Card>
        </Stack>
      )}
    </Box>
  );
}
