import {
  useCallback,
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardActionArea,
  CardContent,
  Chip,
  CircularProgress,
  Divider,
  IconButton,
  Stack,
  Tooltip,
  Typography,
} from "@mui/material";
import AddBusinessIcon from "@mui/icons-material/AddBusiness";
import BuildCircleIcon from "@mui/icons-material/BuildCircle";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import EditIcon from "@mui/icons-material/Edit";
import PeopleIcon from "@mui/icons-material/People";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";
import RefreshIcon from "@mui/icons-material/Refresh";
import SearchIcon from "@mui/icons-material/Search";
import StarBorderIcon from "@mui/icons-material/StarBorder";
import {
  alpha,
} from "@mui/material/styles";
import {
  useNavigate,
} from "react-router-dom";

import PageHeader from "../../components/common/PageHeader";
import KPICard from "../../components/dashboard/KPICard";
import {
  useAuth,
} from "../../context/AuthContext";
import {
  getDashboard,
} from "../../services/dashboardApi";
import {
  getActivitySummary,
  getRecentActivity,
} from "../../services/activityApi";
import OperationalActivityTimeline from "../../ux/OperationalActivityTimeline";
import FavoriteModuleCard from "../../ux/FavoriteModuleCard";
import FavoritesDialog from "../../ux/FavoritesDialog";
import {
  useUX,
} from "../../ux/UXContext";
import SGGLoadingScreen from "../../components/common/SGGLoadingScreen";
import { userDisplayName } from "../../utils/displayValue";


const number = (value) =>
  Number(
    value || 0,
  ).toLocaleString("es-CL");

const money = (value) =>
  Number(
    value || 0,
  ).toLocaleString(
    "es-CL",
    {
      style: "currency",
      currency: "CLP",
      maximumFractionDigits: 0,
    },
  );


function firstValue(
  source,
  keys,
) {
  for (const key of keys) {
    if (
      source?.[key] !== null &&
      source?.[key] !== undefined
    ) {
      return source[key];
    }
  }

  return 0;
}


function greeting() {
  const hour =
    new Date().getHours();

  if (hour < 12) {
    return "Buenos días";
  }

  if (hour < 19) {
    return "Buenas tardes";
  }

  return "Buenas noches";
}


export default function Dashboard() {
  const navigate = useNavigate();
  const {
    usuario,
  } = useAuth();
  const {
    favoriteModules,
    recentModules,
    activity,
    openCommandPalette,
  } = useUX();

  const [
    favoritesOpen,
    setFavoritesOpen,
  ] = useState(false);
  const [
    dashboard,
    setDashboard,
  ] = useState(null);
  const [
    loading,
    setLoading,
  ] = useState(true);
  const [error, setError] =
    useState("");
  const [serverActivity, setServerActivity] = useState([]);
  const [activitySummary, setActivitySummary] = useState(null);
  const [activityLoading, setActivityLoading] = useState(true);
  const [activityError, setActivityError] = useState("");

  const load = useCallback(async () => {
    setLoading(true);
    setError("");

    try {
      const data =
        await getDashboard();

      setDashboard(
        data &&
          typeof data === "object"
          ? data
          : {},
      );
    } catch (requestError) {
      console.error(
        "Error al cargar dashboard",
        requestError,
      );

      setDashboard({});
      setError(
        requestError?.response?.data
          ?.error?.message ||
          requestError?.response?.data
            ?.detail ||
          "No fue posible actualizar los indicadores del panel.",
      );
    } finally {
      setLoading(false);
    }
  }, []);

  const loadActivity = useCallback(async () => {
    setActivityLoading(true);
    setActivityError("");

    try {
      const [feed, summary] = await Promise.all([
        getRecentActivity({ limit: 12 }),
        getActivitySummary(),
      ]);
      setServerActivity(Array.isArray(feed?.items) ? feed.items : []);
      setActivitySummary(summary && typeof summary === "object" ? summary : null);
    } catch (requestError) {
      console.error("Error al cargar actividad operativa", requestError);
      setActivityError(requestError?.message || "No fue posible cargar la actividad del taller.");
    } finally {
      setActivityLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
    loadActivity();
  }, [load, loadActivity]);

  const metrics = useMemo(
    () => [
      {
        title: "Clientes",
        value: number(
          firstValue(
            dashboard,
            [
              "clientes",
              "total_clientes",
            ],
          ),
        ),
        helper:
          "Registros activos en el ERP",
        icon: <PeopleIcon />,
        tone: "primary",
      },
      {
        title: "Vehículos",
        value: number(
          firstValue(
            dashboard,
            [
              "vehiculos",
              "total_vehiculos",
            ],
          ),
        ),
        helper:
          "Activos registrados",
        icon: <DirectionsCarIcon />,
        tone: "info",
      },
      {
        title: "OT abiertas",
        value: number(
          firstValue(
            dashboard,
            [
              "ordenes_abiertas",
              "ot_abiertas",
              "work_orders_open",
            ],
          ),
        ),
        helper:
          "Trabajo pendiente o en curso",
        icon: <BuildCircleIcon />,
        tone: "warning",
      },
      {
        title: "Facturación del mes",
        value: money(
          firstValue(
            dashboard,
            [
              "facturacion_mes",
              "monthly_revenue",
              "ventas_mes",
            ],
          ),
        ),
        helper:
          "Monto informado por el backend",
        icon: <ReceiptLongIcon />,
        tone: "success",
      },
    ],
    [dashboard],
  );

  const userName = userDisplayName(usuario, "equipo SGG");

  return (
    <Box sx={{ minWidth: 0 }}>
      <Card
        sx={{
          mb: 3,
          position: "relative",
          overflow: "hidden",
          borderColor:
            "primary.dark",
          background: (theme) =>
            `linear-gradient(125deg, ${alpha(
              theme.palette.primary
                .dark,
              0.5,
            )} 0%, ${alpha(
              theme.palette.background
                .paper,
              0.96,
            )} 55%, ${alpha(
              theme.palette.secondary
                .dark,
              0.2,
            )} 100%)`,
          "&::after": {
            content: '""',
            position: "absolute",
            width: 300,
            height: 300,
            right: -100,
            top: -155,
            borderRadius: "50%",
            bgcolor: (theme) =>
              alpha(
                theme.palette.primary
                  .main,
                0.15,
              ),
          },
        }}
      >
        <CardContent
          sx={{
            position: "relative",
            zIndex: 1,
            py: {
              xs: 3,
              md: 4,
            },
          }}
        >
          <Stack
            direction={{
              xs: "column",
              lg: "row",
            }}
            gap={3}
           sx={{ justifyContent: "space-between", alignItems: {
              xs: "stretch",
              lg: "center",
            }, }}>
            <Box>
              <Typography
                variant="overline"
                color="primary.light"
                sx={{
                  fontWeight: 850,
                  letterSpacing:
                    "0.11em",
                }}
              >
                Mi espacio de trabajo
              </Typography>

              <Typography
                variant="h3"
                component="h1"
                sx={{
                  mt: 0.25,
                  fontSize: {
                    xs: "2rem",
                    md: "2.65rem",
                  },
                  fontWeight: 900,
                  letterSpacing:
                    "-0.04em",
                }}
              >
                {greeting()},{" "}
                {userName}
              </Typography>

              <Typography
                color="text.secondary"
                sx={{
                  mt: 1,
                  maxWidth: 700,
                  fontSize: {
                    md: "1.03rem",
                  },
                  lineHeight: 1.6,
                }}
              >
                Todo lo importante para
                operar el taller, en un
                espacio adaptado a tu forma
                de trabajar.
              </Typography>
            </Box>

            <Stack
              direction={{
                xs: "column",
                sm: "row",
              }}
              gap={1}
            >
              <Button
                variant="contained"
                size="large"
                startIcon={
                  <SearchIcon />
                }
                onClick={
                  openCommandPalette
                }
              >
                Buscar en SGG
              </Button>

              <Button
                variant="outlined"
                size="large"
                startIcon={<EditIcon />}
                onClick={() =>
                  setFavoritesOpen(true)
                }
              >
                Personalizar
              </Button>
            </Stack>
          </Stack>
        </CardContent>
      </Card>

      <PageHeader
        eyebrow="Control ejecutivo"
        title="Resumen de la operación"
        subtitle={
          "Indicadores entregados por el backend y actualizados bajo demanda."
        }
        actions={
          <Button
            variant="outlined"
            startIcon={
              <RefreshIcon />
            }
            disabled={loading}
            onClick={() => {
              load();
              loadActivity();
            }}
          >
            Actualizar indicadores
          </Button>
        }
      />

      {error && (
        <Alert
          severity="warning"
          sx={{ mb: 2.5 }}
          action={
            <Button
              color="inherit"
              size="small"
              onClick={load}
            >
              Reintentar
            </Button>
          }
        >
          {String(error)}
        </Alert>
      )}

      {loading ? (
        <SGGLoadingScreen
          fullScreen={false}
          compact
          message="Actualizando indicadores..."
        />
      ) : (
        <Box
          aria-label="Indicadores principales"
          sx={{
            display: "grid",
            gridTemplateColumns: {
              xs: "1fr",
              sm:
                "repeat(2, minmax(0, 1fr))",
              xl:
                "repeat(4, minmax(0, 1fr))",
            },
            gap: 2,
            mb: 3,
          }}
        >
          {metrics.map((metric) => (
            <KPICard
              key={metric.title}
              {...metric}
            />
          ))}
        </Box>
      )}

      <Stack
        direction={{
          xs: "column",
          xl: "row",
        }}
        gap={2.5}
       sx={{ alignItems: "stretch", }}>
        <Stack
          gap={2.5}
          sx={{ flex: 1.65 }}
        >
          <Card>
            <CardContent>
              <Stack
                direction={{
                  xs: "column",
                  sm: "row",
                }}
                gap={1}
                sx={{ justifyContent: "space-between", alignItems: {
                  xs: "flex-start",
                  sm: "center",
                },  mb: 2 }}
              >
                <Box>
                  <Typography variant="h6">
                    Mis favoritos
                  </Typography>

                  <Typography
                    variant="body2"
                    color="text.secondary"
                    sx={{ mt: 0.35 }}
                  >
                    Accesos definidos para
                    tu sesión de trabajo.
                  </Typography>
                </Box>

                <Button
                  size="small"
                  startIcon={<EditIcon />}
                  onClick={() =>
                    setFavoritesOpen(
                      true,
                    )
                  }
                >
                  Editar favoritos
                </Button>
              </Stack>

              {favoriteModules.length >
              0 ? (
                <Box
                  sx={{
                    display: "grid",
                    gridTemplateColumns: {
                      xs: "1fr",
                      sm:
                        "repeat(2, minmax(0, 1fr))",
                      lg:
                        "repeat(3, minmax(0, 1fr))",
                    },
                    gap: 1.5,
                  }}
                >
                  {favoriteModules.map(
                    (module) => (
                      <FavoriteModuleCard
                        key={
                          module.id
                        }
                        module={module}
                      />
                    ),
                  )}
                </Box>
              ) : (
                <Stack
                  sx={{
                    py: 4,
                    alignItems:
                      "center",
                    textAlign:
                      "center",
                  }}
                >
                  <StarBorderIcon
                    color="disabled"
                    sx={{
                      fontSize: 44,
                    }}
                  />

                  <Typography
                    sx={{
                      mt: 1,
                      fontWeight: 750,
                    }}
                  >
                    Personaliza tu panel
                  </Typography>

                  <Typography
                    variant="body2"
                    color="text.secondary"
                    sx={{
                      mt: 0.5,
                      maxWidth: 430,
                    }}
                  >
                    Selecciona los módulos
                    que necesitas tener a
                    mano cada día.
                  </Typography>

                  <Button
                    variant="contained"
                    sx={{ mt: 2 }}
                    onClick={() =>
                      setFavoritesOpen(
                        true,
                      )
                    }
                  >
                    Elegir favoritos
                  </Button>
                </Stack>
              )}
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Typography variant="h6">
                Módulos recientes
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{
                  mt: 0.35,
                  mb: 2,
                }}
              >
                Continúa rápidamente desde
                los últimos espacios que
                utilizaste.
              </Typography>

              {recentModules.length >
              0 ? (
                <Box
                  sx={{
                    display: "grid",
                    gridTemplateColumns: {
                      xs: "1fr",
                      sm:
                        "repeat(2, minmax(0, 1fr))",
                      lg:
                        "repeat(4, minmax(0, 1fr))",
                    },
                    gap: 1.25,
                  }}
                >
                  {recentModules
                    .slice(0, 4)
                    .map((module) => {
                      const Icon =
                        module.icon;

                      return (
                        <Card
                          key={
                            module.id
                          }
                          variant="outlined"
                          sx={{
                            boxShadow:
                              "none",
                          }}
                        >
                          <CardActionArea
                            onClick={() =>
                              navigate(
                                module.route,
                              )
                            }
                            sx={{
                              p: 1.75,
                              height:
                                "100%",
                            }}
                          >
                            <Stack
                              direction="row"
                              gap={1.25}
                             sx={{ alignItems: "center", }}>
                              <Box
                                aria-hidden="true"
                                sx={{
                                  width: 38,
                                  height: 38,
                                  borderRadius: 1.5,
                                  display: "grid",
                                  placeItems:
                                    "center",
                                  bgcolor:
                                    "primary.main",
                                  color:
                                    "primary.contrastText",
                                  flexShrink: 0,
                                }}
                              >
                                <Icon
                                  sx={{
                                    fontSize: 20,
                                  }}
                                />
                              </Box>

                              <Box
                                sx={{
                                  minWidth: 0,
                                }}
                              >
                                <Typography
                                  noWrap
                                  sx={{
                                    fontWeight: 750,
                                  }}
                                >
                                  {
                                    module.shortTitle
                                  }
                                </Typography>

                                <Typography
                                  variant="caption"
                                  color="text.secondary"
                                  noWrap
                                  sx={{
                                    display:
                                      "block",
                                  }}
                                >
                                  {
                                    module.group
                                  }
                                </Typography>
                              </Box>
                            </Stack>
                          </CardActionArea>
                        </Card>
                      );
                    })}
                </Box>
              ) : (
                <Typography
                  variant="body2"
                  color="text.secondary"
                >
                  Visita un módulo para que
                  aparezca en esta sección.
                </Typography>
              )}
            </CardContent>
          </Card>
        </Stack>

        <Card
          sx={{
            flex: 0.72,
            minWidth: {
              xl: 340,
            },
          }}
        >
          <CardContent>
            <Stack
              direction="row"
              gap={1}
             sx={{ justifyContent: "space-between", alignItems: "center", }}>
              <Box>
                <Typography variant="h6">
                  Actividad reciente
                </Typography>

                <Typography
                  variant="body2"
                  color="text.secondary"
                  sx={{ mt: 0.35 }}
                >
                  Actividad real registrada por el backend.
                  {activitySummary?.today !== undefined
                    ? ` ${activitySummary.today} eventos hoy.`
                    : ""}
                </Typography>
              </Box>

              <Tooltip title="Abrir centro de comandos">
                <IconButton
                  aria-label="Abrir centro de comandos"
                  onClick={loadActivity}
                >
                  <RefreshIcon />
                </IconButton>
              </Tooltip>
            </Stack>

            <Divider
              sx={{ my: 2 }}
            />

            <OperationalActivityTimeline
              items={serverActivity.length > 0 ? serverActivity : activity}
              loading={activityLoading}
              error={activityError}
              onReload={loadActivity}
            />
          </CardContent>
        </Card>
      </Stack>

      <FavoritesDialog
        open={favoritesOpen}
        onClose={() =>
          setFavoritesOpen(false)
        }
      />
    </Box>
  );
}
