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
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  Typography,
} from "@mui/material";
import RefreshIcon from "@mui/icons-material/Refresh";

import LoadingPanel from "../../components/common/LoadingPanel";
import PageHeader from "../../components/common/PageHeader";
import CashFlowTable from "../../components/compras/treasury/CashFlowTable";
import SupplierExposureTable from "../../components/compras/treasury/SupplierExposureTable";
import TreasurySummaryCards from "../../components/compras/treasury/TreasurySummaryCards";
import useNotice from "../../hooks/useNotice";
import {
  getApiErrorMessage,
} from "../../utils/apiErrors";
import {
  asArray,
} from "../../utils/collections";
import {
  obtenerDashboardTesoreria,
} from "../../services/purchasingApi";


import "../../styles/financeVisual.css";
export default function TesoreriaPage() {
  const [days, setDays] = useState(30);
  const [data, setData] =
    useState(null);
  const [loading, setLoading] =
    useState(true);
  const {
    notice,
    showNotice,
    clearNotice,
  } = useNotice();

  const load = useCallback(async () => {
    setLoading(true);

    try {
      setData(
        await obtenerDashboardTesoreria({
          days,
        }),
      );
    } catch (error) {
      showNotice(
        "error",
        getApiErrorMessage(
          error,
          "No fue posible cargar tesorería.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }, [days, showNotice]);

  useEffect(() => {
    load();
  }, [load]);

  const actions = (
    <>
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
          {[7, 30, 60, 90].map(
            (value) => (
              <MenuItem
                key={value}
                value={value}
              >
                {value} días
              </MenuItem>
            ),
          )}
        </Select>
      </FormControl>

      <Button
        variant="outlined"
        startIcon={<RefreshIcon />}
        onClick={load}
      >
        Actualizar
      </Button>
    </>
  );

  return (
    <Box className="sgg-finance-page">
      <PageHeader
        title="Tesorería"
        subtitle={
          "Proyección de pagos, vencimientos y exposición por proveedor."
        }
        actions={actions}
      />

      {notice && (
        <Alert
          severity={notice.severity}
          onClose={clearNotice}
          sx={{ mb: 2 }}
        >
          {notice.message}
        </Alert>
      )}

      <TreasurySummaryCards
        summary={data?.resumen}
      />

      {loading ? (
        <LoadingPanel minHeight={300} />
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
                rows={asArray(
                  data?.flujo_diario,
                )}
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
                rows={asArray(
                  data
                    ?.exposicion_proveedores,
                )}
              />
            </CardContent>
          </Card>
        </Stack>
      )}
    </Box>
  );
}
