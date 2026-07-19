import { useState } from "react";
import {
  Alert,
  Box,
  Button,
  CircularProgress,
  Divider,
  Link,
  Paper,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import {
  alpha,
} from "@mui/material/styles";
import {
  Navigate,
  useLocation,
  useNavigate,
} from "react-router-dom";

import logo from "../assets/sgg-logo.png";
import {
  useAuth,
} from "../context/AuthContext";
import SGGFullName from "../components/common/SGGFullName";


const WEBSITE = "https://www.mantenimientosgg.cl";


export default function Login() {
  const {
    login,
    autenticado,
  } = useAuth();
  const navigate = useNavigate();
  const location = useLocation();
  const [correo, setCorreo] =
    useState("");
  const [password, setPassword] =
    useState("");
  const [error, setError] =
    useState("");
  const [enviando, setEnviando] =
    useState(false);

  if (autenticado) {
    return (
      <Navigate
        to="/"
        replace
      />
    );
  }

  async function handleSubmit(event) {
    event.preventDefault();
    setError("");
    setEnviando(true);

    try {
      await login(
        correo.trim(),
        password,
      );

      navigate(
        location.state?.from
          ?.pathname || "/",
        { replace: true },
      );
    } catch (err) {
      setError(
        err.response?.data?.error
          ?.message ||
          err.response?.data
            ?.detail ||
          "No fue posible iniciar sesión",
      );
    } finally {
      setEnviando(false);
    }
  }

  return (
    <Box
      sx={{
        minHeight: "100vh",
        display: "grid",
        gridTemplateColumns: {
          xs: "1fr",
          lg: "minmax(380px, 0.92fr) minmax(440px, 1.08fr)",
        },
        bgcolor:
          "background.default",
        overflow: "hidden",
      }}
    >
      <Stack
        component="section"
        aria-label="Presentación SGG ERP"
        sx={{
          position: "relative",
          display: {
            xs: "none",
            lg: "flex",
          },
          minHeight: "100vh",
          justifyContent: "space-between",
          px: {
            lg: 6,
            xl: 9,
          },
          py: 6,
          color: "common.white",
          overflow: "hidden",
          backgroundImage:
            "radial-gradient(circle at 18% 20%, rgba(20,126,255,.30), transparent 30%), " +
            "radial-gradient(circle at 88% 82%, rgba(49,204,135,.18), transparent 32%), " +
            "linear-gradient(145deg, #07111f 0%, #0d2035 52%, #0b3140 100%)",
          "&::before": {
            content: '""',
            position: "absolute",
            width: 480,
            height: 480,
            borderRadius: "50%",
            right: -230,
            top: -180,
            border:
              "1px solid rgba(255,255,255,.10)",
            boxShadow:
              "0 0 0 70px rgba(255,255,255,.025), 0 0 0 145px rgba(255,255,255,.018)",
          },
          "&::after": {
            content: '""',
            position: "absolute",
            inset: 0,
            opacity: 0.16,
            backgroundImage:
              "linear-gradient(rgba(255,255,255,.035) 1px, transparent 1px), " +
              "linear-gradient(90deg, rgba(255,255,255,.035) 1px, transparent 1px)",
            backgroundSize:
              "38px 38px",
            pointerEvents: "none",
          },
        }}
      >
        <Stack
          direction="row"
          sx={{
            position: "relative",
            zIndex: 1,
            alignItems: "center",
            gap: 1.5,
          }}
        >
          <Box
            component="img"
            src={logo}
            alt="Logo SGG"
            sx={{
              width: 64,
              height: 64,
              objectFit: "contain",
              borderRadius: "50%",
              bgcolor:
                "rgba(255,255,255,.96)",
              boxShadow:
                "0 12px 30px rgba(0,0,0,.28)",
            }}
          />

          <Box>
            <Typography
              variant="h5"
              sx={{
                fontWeight: 900,
                letterSpacing:
                  "-0.03em",
              }}
            >
              SGG ERP
            </Typography>

            <Typography
              variant="body2"
              sx={{
                color:
                  "rgba(255,255,255,.72)",
              }}
            >
              <SGGFullName />
            </Typography>
          </Box>
        </Stack>

        <Box
          sx={{
            position: "relative",
            zIndex: 1,
            maxWidth: 620,
            py: 6,
          }}
        >
          <Typography
            variant="overline"
            sx={{
              color: "primary.light",
              fontWeight: 900,
              letterSpacing: ".16em",
            }}
          >
            Control total de tu operación
          </Typography>

          <Typography
            component="h1"
            sx={{
              mt: 1.5,
              maxWidth: 590,
              fontSize: {
                lg: "3.25rem",
                xl: "4.25rem",
              },
              lineHeight: 1.02,
              fontWeight: 950,
              letterSpacing: "-0.055em",
            }}
          >
            Confianza que mueve tu negocio
          </Typography>

          <Typography
            sx={{
              mt: 2.25,
              maxWidth: 540,
              color:
                "rgba(255,255,255,.72)",
              fontSize: "1.05rem",
              lineHeight: 1.75,
            }}
          >
            Centraliza clientes, vehículos,
            órdenes de trabajo, inventario,
            compras, finanzas y programación
            del taller en una sola plataforma.
          </Typography>

          <Stack
            direction="row"
            sx={{
              mt: 4,
              alignItems: "center",
              gap: 1.25,
              flexWrap: "wrap",
            }}
          >
            {["Planificación", "Control", "Reportes"].map((item) => (
              <Box
                key={item}
                sx={{
                  px: 1.5,
                  py: 0.75,
                  borderRadius: 999,
                  border:
                    "1px solid rgba(255,255,255,.16)",
                  bgcolor:
                    "rgba(255,255,255,.055)",
                  fontSize: ".78rem",
                  fontWeight: 750,
                }}
              >
                {item}
              </Box>
            ))}
          </Stack>
        </Box>

        <Link
          href={WEBSITE}
          target="_blank"
          rel="noopener noreferrer"
          underline="hover"
          sx={{
            position: "relative",
            zIndex: 1,
            alignSelf: "flex-start",
            color:
              "rgba(255,255,255,.78)",
            fontWeight: 750,
          }}
        >
          www.mantenimientosgg.cl
        </Link>
      </Stack>

      <Stack
        component="main"
        sx={{
          position: "relative",
          minHeight: "100vh",
          justifyContent: "center",
          alignItems: "center",
          px: {
            xs: 2,
            sm: 4,
            xl: 8,
          },
          py: 4,
          backgroundImage: (theme) =>
            `radial-gradient(circle at 50% 20%, ${alpha(
              theme.palette.primary.main,
              0.11,
            )}, transparent 35%)`,
        }}
      >
        <Paper
          component="form"
          onSubmit={handleSubmit}
          elevation={0}
          sx={{
            width: "100%",
            maxWidth: 470,
            p: {
              xs: 3,
              sm: 4.5,
            },
            border: 1,
            borderColor: "divider",
            borderRadius: 3,
            bgcolor: (theme) =>
              alpha(
                theme.palette.background.paper,
                0.94,
              ),
            boxShadow:
              "0 28px 80px rgba(0,0,0,.28)",
            backdropFilter:
              "blur(16px)",
          }}
        >
          <Stack sx={{ gap: 2.5 }}>
            <Stack
              direction="row"
              sx={{
                display: {
                  xs: "flex",
                  lg: "none",
                },
                alignItems: "center",
                gap: 1.25,
              }}
            >
              <Box
                component="img"
                src={logo}
                alt="Logo SGG"
                sx={{
                  width: 58,
                  height: 58,
                  objectFit: "contain",
                  borderRadius: "50%",
                  bgcolor: "common.white",
                }}
              />

              <Box>
                <Typography
                  variant="h5"
                  sx={{ fontWeight: 900 }}
                >
                  SGG ERP
                </Typography>

                <Typography
                  variant="caption"
                  color="text.secondary"
                >
                  Confianza que mueve tu negocio
                </Typography>
              </Box>
            </Stack>

            <Box>
              <Typography
                variant="overline"
                color="primary"
                sx={{
                  fontWeight: 900,
                  letterSpacing: ".12em",
                }}
              >
                Acceso seguro
              </Typography>

              <Typography
                component="h2"
                variant="h4"
                sx={{
                  mt: 0.4,
                  fontWeight: 900,
                  letterSpacing:
                    "-0.035em",
                }}
              >
                Bienvenido a SGG
              </Typography>

              <Typography
                color="text.secondary"
                sx={{ mt: 0.75 }}
              >
                Ingresa tus credenciales para
                continuar con la gestión del taller.
              </Typography>
            </Box>

            <Divider />

            {error && (
              <Alert severity="error">
                {error}
              </Alert>
            )}

            <TextField
              label="Correo electrónico"
              type="email"
              value={correo}
              onChange={(event) =>
                setCorreo(
                  event.target.value,
                )
              }
              required
              autoFocus
              fullWidth
              autoComplete="email"
            />

            <TextField
              label="Contraseña"
              type="password"
              value={password}
              onChange={(event) =>
                setPassword(
                  event.target.value,
                )
              }
              required
              fullWidth
              autoComplete="current-password"
            />

            <Button
              type="submit"
              variant="contained"
              size="large"
              disabled={enviando}
              sx={{
                minHeight: 48,
                fontWeight: 850,
              }}
            >
              {enviando ? (
                <Stack
                  direction="row"
                  sx={{
                    alignItems: "center",
                    gap: 1,
                  }}
                >
                  <CircularProgress
                    size={20}
                    color="inherit"
                  />
                  Validando acceso...
                </Stack>
              ) : (
                "Ingresar a SGG"
              )}
            </Button>

            <Stack
              sx={{
                alignItems: "center",
                gap: 0.35,
                pt: 0.5,
              }}
            >
              <Link
                href={WEBSITE}
                target="_blank"
                rel="noopener noreferrer"
                underline="hover"
                sx={{ fontWeight: 750 }}
              >
                www.mantenimientosgg.cl
              </Link>

              <Typography
                variant="caption"
                color="text.secondary"
                sx={{ textAlign: "center" }}
              >
                Confianza que mueve tu negocio
              </Typography>
            </Stack>
          </Stack>
        </Paper>

        <Typography
          variant="caption"
          color="text.disabled"
          sx={{
            mt: 2.5,
            textAlign: "center",
          }}
        >
          <SGGFullName />
        </Typography>
      </Stack>
    </Box>
  );
}
