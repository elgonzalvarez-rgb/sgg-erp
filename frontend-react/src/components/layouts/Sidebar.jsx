import {
  Box,
  Collapse,
  Divider,
  Drawer,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Typography,
} from "@mui/material";
import AccountBalanceIcon from "@mui/icons-material/AccountBalance";
import AccountBalanceWalletIcon from "@mui/icons-material/AccountBalanceWallet";
import AssessmentIcon from "@mui/icons-material/Assessment";
import AssignmentIcon from "@mui/icons-material/Assignment";
import CalendarMonthIcon from "@mui/icons-material/CalendarMonth";
import DashboardCustomizeIcon from "@mui/icons-material/DashboardCustomize";
import DashboardIcon from "@mui/icons-material/Dashboard";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import FactCheckIcon from "@mui/icons-material/FactCheck";
import InventoryIcon from "@mui/icons-material/Inventory";
import LocalShippingIcon from "@mui/icons-material/LocalShipping";
import ManageAccountsIcon from "@mui/icons-material/ManageAccounts";
import MenuBookIcon from "@mui/icons-material/MenuBook";
import PeopleIcon from "@mui/icons-material/People";
import PlaylistAddCheckIcon from "@mui/icons-material/PlaylistAddCheck";
import PrecisionManufacturingIcon from "@mui/icons-material/PrecisionManufacturing";
import RequestQuoteIcon from "@mui/icons-material/RequestQuote";
import SavingsIcon from "@mui/icons-material/Savings";
import ShoppingCartCheckoutIcon from "@mui/icons-material/ShoppingCartCheckout";
import SyncAltIcon from "@mui/icons-material/SyncAlt";
import TimelineIcon from "@mui/icons-material/Timeline";
import UploadFileIcon from "@mui/icons-material/UploadFile";
import VerifiedUserIcon from "@mui/icons-material/VerifiedUser";
import {
  useEffect,
  useMemo,
  useState,
} from "react";
import {
  Link,
  useLocation,
} from "react-router-dom";

import {
  useAuth,
} from "../../context/AuthContext";
import { isLeadershipUser } from "../../auth/LeadershipRoute";


const STORAGE_KEY =
  "sgg_sidebar_groups_v1";


const GROUPS = [
  {
    id: "operation",
    label: "Operaciones",
    items: [
      [
        "Operación integral",
        <DashboardCustomizeIcon />,
        "/operacion-integral",
        "dashboard.view",
      ],
      [
        "Recepción",
        <FactCheckIcon />,
        "/recepcion",
        "receptions.view",
      ],
      [
        "Programación del taller",
        <CalendarMonthIcon />,
        "/agenda",
        "receptions.view",
      ],
      [
        "Órdenes de trabajo",
        <AssignmentIcon />,
        "/ot",
        "work_orders.view",
      ],
      [
        "Cotizaciones",
        <RequestQuoteIcon />,
        "/cotizaciones",
        "quotes.manage",
      ],
      [
        "Mantenimiento preventivo",
        <CalendarMonthIcon />,
        "/mantenimiento/preventivo",
        "maintenance.view",
      ],
      [
        "Reportes ejecutivos",
        <AssessmentIcon />,
        "/reportes/ejecutivos",
        "reports.view",
      ],
    ],
  },
  {
    id: "master-data",
    label: "Configuración",
    items: [
      [
        "Clientes",
        <PeopleIcon />,
        "/clientes",
        "clients.view",
      ],
      [
        "Vehículos y Equipos",
        <DirectionsCarIcon />,
        "/vehiculos",
        "vehicles.view",
      ],
      [
        "Importar datos",
        <UploadFileIcon />,
        "/importacion",
        "settings.manage",
      ],
      [
        "Usuarios",
        <ManageAccountsIcon />,
        "/usuarios",
        "users.view",
      ],
      [
        "Portal del cliente",
        <PeopleIcon />,
        "/clientes/portal",
        "clients.view",
      ],
      ["Plan y capacidad", <ManageAccountsIcon />, "/configuracion/plan", "settings.manage"],
      ["Preparación Pro RC", <VerifiedUserIcon />, "/sistema/preparacion-pro", "settings.manage"],
    ],
  },
  {
    id: "purchasing",
    label: "Compras e Inventario",
    items: [
      [
        "Inventario",
        <InventoryIcon />,
        "/compras/inventario",
        "inventory.view",
      ],
      [
        "Panel de compras e inventario",
        <DashboardCustomizeIcon />,
        "/compras",
        "purchasing.view",
      ],
      [
        "Conciliación de compras",
        <FactCheckIcon />,
        "/compras/conciliacion",
        "purchasing.view",
      ],
      [
        "Órdenes de compra",
        <ShoppingCartCheckoutIcon />,
        "/compras/ordenes",
        "purchasing.view",
      ],
      [
        "Proveedores",
        <LocalShippingIcon />,
        "/compras/proveedores",
        "purchasing.view",
      ],
      [
        "Reportes de compras",
        <AssessmentIcon />,
        "/compras/reportes",
        "purchasing.view",
      ],
      [
        "Solicitudes de compra",
        <PlaylistAddCheckIcon />,
        "/compras/solicitudes",
        "purchasing.view",
      ],
    ],
  },
  {
    id: "finance",
    label: "Finanzas",
    items: [
      [
        "Rentabilidad por OT",
        <AssessmentIcon />,
        "/finanzas/rentabilidad",
        "finance.view",
      ],
      [
        "Conciliación bancaria",
        <SyncAltIcon />,
        "/compras/conciliacion-bancaria",
        "finance.view",
      ],
      [
        "Cuentas por pagar",
        <AccountBalanceWalletIcon />,
        "/compras/cuentas-por-pagar",
        "finance.view",
      ],
      [
        "Flujo de caja",
        <TimelineIcon />,
        "/compras/flujo-caja-proyectado",
        "finance.view",
      ],
      [
        "Presupuesto",
        <SavingsIcon />,
        "/compras/presupuesto",
        "finance.view",
      ],
      [
        "Programación de pagos",
        <EventAvailableIcon />,
        "/compras/programacion-pagos",
        "finance.view",
      ],
      [
        "Tesorería",
        <AccountBalanceIcon />,
        "/compras/tesoreria",
        "finance.view",
      ],
      [
        "Contabilidad general",
        <MenuBookIcon />,
        "/compras/contabilidad",
        "finance.view",
      ],
    ],
  },
];

const MECHANIC_GROUPS = [
  {
    id: "mechanic-work",
    label: "Trabajo técnico",
    items: [
      ["Nueva intervención", <FactCheckIcon />, "/mi-trabajo/nueva", "receptions.create"],
      ["Mi trabajo", <PrecisionManufacturingIcon />, "/mi-trabajo", "work_orders.view"],
      ["Mi historial de OT", <AssignmentIcon />, "/mi-historial", "work_orders.view"],
    ],
  },
];


function selectedPath(
  pathname,
  route,
) {
  return route === "/"
    ? pathname === "/"
    : pathname === route ||
        pathname.startsWith(
          `${route}/`,
        );
}


function readInitialState() {
  const defaults =
    Object.fromEntries(
      GROUPS.map((group) => [
        group.id,
        true,
      ]),
    );

  try {
    const stored = JSON.parse(
      localStorage.getItem(
        STORAGE_KEY,
      ) || "{}",
    );

    return {
      ...defaults,
      ...stored,
    };
  } catch {
    return defaults;
  }
}


export default function Sidebar({
  mobileOpen,
  onMobileClose,
  desktop,
  drawerWidth = 236,
  topOffset = 68,
}) {
  const location =
    useLocation();
  const {
    hasPermission,
    usuario,
  } = useAuth();
  const [
    expanded,
    setExpanded,
  ] = useState(
    readInitialState,
  );

  const visibleGroups =
    useMemo(
      () =>
        (usuario?.role?.code === "TECNICO" ? MECHANIC_GROUPS : GROUPS).map(
          (group) => ({
            ...group,
            items:
              group.items.filter(
                (item) =>
                  hasPermission(
                    item[3],
                  ),
              ),
          }),
        ).filter(
          (group) =>
            group.items.length > 0,
        ),
      [hasPermission, usuario?.role?.code],
    );

  useEffect(() => {
    localStorage.setItem(
      STORAGE_KEY,
      JSON.stringify(expanded),
    );
  }, [expanded]);

  useEffect(() => {
    const activeGroup =
      visibleGroups.find(
        (group) =>
          group.items.some(
            (item) =>
              selectedPath(
                location.pathname,
                item[2],
              ),
          ),
      );

    if (
      activeGroup &&
      !expanded[
        activeGroup.id
      ]
    ) {
      setExpanded(
        (current) => ({
          ...current,
          [activeGroup.id]:
            true,
        }),
      );
    }
  }, [
    expanded,
    location.pathname,
    visibleGroups,
  ]);

  function toggleGroup(
    groupId,
  ) {
    setExpanded(
      (current) => ({
        ...current,
        [groupId]:
          !current[groupId],
      }),
    );
  }

  const content = (
    <Box
      component="nav"
      aria-label="Navegación principal"
      sx={{
        height: "100%",
        display: "flex",
        flexDirection: "column",
      }}
    >
      <Box
        sx={{
          flex: 1,
          overflowY: "auto",
          py: 0.75,
          scrollbarWidth: "thin",
        }}
      >
        {hasPermission("dashboard.view") && isLeadershipUser(usuario) && (
          <>
            <List disablePadding sx={{ px: 0.75, pb: 0.65 }}>
              <ListItemButton
                component={Link}
                to="/"
                selected={selectedPath(location.pathname, "/")}
                onClick={desktop ? undefined : onMobileClose}
                sx={{
                  minHeight: 43,
                  borderRadius: 1.5,
                  px: 1.35,
                }}
              >
                <ListItemIcon sx={{ minWidth: 34 }}>
                  <DashboardIcon fontSize="small" />
                </ListItemIcon>
                <ListItemText
                  primary="Inicio"
                  secondary="Dashboard principal"
                  primaryTypographyProps={{ fontWeight: 850, noWrap: true }}
                  secondaryTypographyProps={{ fontSize: "0.68rem", noWrap: true }}
                />
              </ListItemButton>
            </List>
            <Divider sx={{ mx: 1.2, mb: 0.65 }} />
          </>
        )}

        {visibleGroups.map(
          (group) => {
            const open =
              expanded[group.id];

            return (
              <Box
                key={group.id}
                sx={{
                  mb: 0.35,
                }}
              >
                <ListItemButton
                  onClick={() =>
                    toggleGroup(
                      group.id,
                    )
                  }
                  aria-expanded={
                    open
                  }
                  aria-controls={`${group.id}-menu`}
                  sx={{
                    minHeight: 35,
                    mx: 0.75,
                    px: 1.1,
                    borderRadius: 1.25,
                    color:
                      "text.secondary",
                    "&:hover": {
                      bgcolor:
                        "action.hover",
                      color:
                        "text.primary",
                    },
                  }}
                >
                  <Box
                    component="span"
                    aria-hidden="true"
                    sx={{
                      width: 18,
                      mr: 0.65,
                      flexShrink: 0,
                      fontSize:
                        "0.72rem",
                      textAlign:
                        "center",
                      transform: open
                        ? "rotate(0deg)"
                        : "rotate(-90deg)",
                      transition:
                        "transform 140ms ease",
                    }}
                  >
                    ▼
                  </Box>

                  <ListItemText
                    primary={
                      group.label
                    }
                    primaryTypographyProps={{
                      noWrap: true,
                      variant:
                        "overline",
                      fontSize:
                        "0.66rem",
                      fontWeight: 900,
                      letterSpacing:
                        "0.105em",
                    }}
                  />

                  <Typography
                    variant="caption"
                    color="text.disabled"
                    sx={{
                      ml: 0.5,
                      fontWeight: 750,
                    }}
                  >
                    {
                      group.items
                        .length
                    }
                  </Typography>
                </ListItemButton>

                <Collapse
                  in={open}
                  timeout="auto"
                  unmountOnExit
                >
                  <List
                    id={`${group.id}-menu`}
                    disablePadding
                    sx={{
                      px: 0.75,
                      pt: 0.2,
                    }}
                  >
                    {group.items.map(
                      ([
                        text,
                        icon,
                        route,
                      ]) => {
                        const selected =
                          selectedPath(
                            location.pathname,
                            route,
                          );

                        return (
                          <ListItemButton
                            key={
                              route
                            }
                            component={
                              Link
                            }
                            to={route}
                            selected={
                              selected
                            }
                            onClick={
                              desktop
                                ? undefined
                                : onMobileClose
                            }
                            sx={{
                              minHeight: 38,
                              mb: 0.18,
                              borderRadius: 1.35,
                              px: 1,
                              "&.Mui-selected":
                                {
                                  bgcolor:
                                    "primary.main",
                                  color:
                                    "primary.contrastText",
                                  "&:hover":
                                    {
                                      bgcolor:
                                        "primary.dark",
                                    },
                                  "& .MuiListItemIcon-root":
                                    {
                                      color:
                                        "inherit",
                                    },
                                },
                            }}
                          >
                            <ListItemIcon
                              sx={{
                                minWidth: 34,
                                color:
                                  selected
                                    ? "inherit"
                                    : "text.secondary",
                                "& svg":
                                  {
                                    fontSize:
                                      "1.12rem",
                                  },
                              }}
                            >
                              {icon}
                            </ListItemIcon>

                            <ListItemText
                              primary={
                                text
                              }
                              primaryTypographyProps={{
                                noWrap: true,
                                fontSize:
                                  "0.835rem",
                                fontWeight:
                                  selected
                                    ? 750
                                    : 550,
                              }}
                            />
                          </ListItemButton>
                        );
                      },
                    )}
                  </List>
                </Collapse>

                <Divider
                  sx={{
                    mt: 0.55,
                    mx: 1.25,
                  }}
                />
              </Box>
            );
          },
        )}
      </Box>
    </Box>
  );

  return (
    <>
      <Drawer
        variant="temporary"
        open={mobileOpen}
        onClose={
          onMobileClose
        }
        ModalProps={{
          keepMounted: true,
        }}
        sx={{
          display: {
            xs: "block",
            md: "none",
          },
          "& .MuiDrawer-paper":
            {
              width:
                drawerWidth,
              boxSizing:
                "border-box",
              top: `${topOffset}px`,
              height: `calc(100% - ${topOffset}px)`,
            },
        }}
      >
        {content}
      </Drawer>

      <Drawer
        variant="permanent"
        open
        sx={{
          display: {
            xs: "none",
            md: "block",
          },
          width: drawerWidth,
          flexShrink: 0,
          "& .MuiDrawer-paper":
            {
              width:
                drawerWidth,
              boxSizing:
                "border-box",
              borderRight: 1,
              borderColor:
                "divider",
              top: `${topOffset}px`,
              height: `calc(100% - ${topOffset}px)`,
            },
        }}
      >
        {content}
      </Drawer>
    </>
  );
}
