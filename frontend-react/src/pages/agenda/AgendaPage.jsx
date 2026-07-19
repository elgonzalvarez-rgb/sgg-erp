import {
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  Alert,
  Box,
  Button,
  ButtonGroup,
  Card,
  CardContent,
  Chip,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Divider,
  FormControl,
  IconButton,
  InputLabel,
  MenuItem,
  Select,
  Snackbar,
  Stack,
  Tab,
  Tabs,
  TextField,
  Tooltip,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import AssignmentIcon from "@mui/icons-material/Assignment";
import BuildIcon from "@mui/icons-material/Build";
import ChevronLeftIcon from "@mui/icons-material/ChevronLeft";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import DirectionsCarIcon from "@mui/icons-material/DirectionsCar";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import PeopleIcon from "@mui/icons-material/People";
import SaveIcon from "@mui/icons-material/Save";
import TodayIcon from "@mui/icons-material/Today";

import PageHeader from "../../components/common/PageHeader";
import {
  useAuth,
} from "../../context/AuthContext";
import {
  userDisplayName,
} from "../../utils/displayValue";
import {
  DEFAULT_RESOURCES,
  DEFAULT_SETTINGS,
  newAgendaId,
} from "../../features/agenda/agendaStorage";
import { loadSchedulingState, saveSchedulingState } from "../../api/schedulingApi";


const TYPES = [
  ["RECEPCION", "Recepción", "primary"],
  ["ENTREGA", "Entrega", "success"],
  ["MANTENCION", "Mantención", "warning"],
  ["RECORDATORIO", "Recordatorio", "info"],
  ["OT", "Orden de trabajo", "secondary"],
];

const STATUSES = [
  ["PROGRAMADA", "Programada", "default"],
  ["CONFIRMADA", "Confirmada", "info"],
  ["EN_PROCESO", "En proceso", "warning"],
  ["COMPLETADA", "Completada", "success"],
  ["ATRASADA", "Atrasada", "error"],
];

const WEEKDAYS = [
  "Lun",
  "Mar",
  "Mié",
  "Jue",
  "Vie",
  "Sáb",
  "Dom",
];


function infoFrom(
  collection,
  value,
  fallback,
) {
  const result =
    collection.find(
      ([code]) => code === value,
    ) || fallback;

  return {
    code: result[0],
    label: result[1],
    color: result[2],
  };
}


function typeInfo(value) {
  return infoFrom(
    TYPES,
    value,
    TYPES[3],
  );
}


function statusInfo(value) {
  return infoFrom(
    STATUSES,
    value,
    STATUSES[0],
  );
}


function startOfDay(value) {
  const date = new Date(value);
  date.setHours(0, 0, 0, 0);
  return date;
}


function dateKey(value) {
  const date = new Date(value);

  return [
    date.getFullYear(),
    String(
      date.getMonth() + 1,
    ).padStart(2, "0"),
    String(
      date.getDate(),
    ).padStart(2, "0"),
  ].join("-");
}


function addDays(value, amount) {
  const date = new Date(value);
  date.setDate(
    date.getDate() + amount,
  );
  return date;
}


function addMonths(value, amount) {
  const date = new Date(value);
  date.setDate(1);
  date.setMonth(
    date.getMonth() + amount,
  );
  return date;
}


function startOfWeek(value) {
  const date = startOfDay(value);
  const weekday =
    (date.getDay() + 6) % 7;

  date.setDate(
    date.getDate() - weekday,
  );

  return date;
}


function monthDays(value) {
  const first = new Date(
    value.getFullYear(),
    value.getMonth(),
    1,
  );
  const start = startOfWeek(first);

  return Array.from(
    { length: 42 },
    (_, index) =>
      addDays(start, index),
  );
}


function weekDays(value) {
  const start = startOfWeek(value);

  return Array.from(
    { length: 7 },
    (_, index) =>
      addDays(start, index),
  );
}


function localInput(value) {
  const date = new Date(value);
  const offset =
    date.getTimezoneOffset() *
    60000;

  return new Date(
    date.getTime() - offset,
  )
    .toISOString()
    .slice(0, 16);
}


function time(value) {
  return new Date(
    value,
  ).toLocaleTimeString(
    "es-CL",
    {
      hour: "2-digit",
      minute: "2-digit",
    },
  );
}


function durationHours(event) {
  const milliseconds =
    new Date(event.end) -
    new Date(event.start);

  return Math.max(
    0,
    milliseconds / 3600000,
  );
}


function emptyEvent(initialDate) {
  const start = new Date(
    initialDate || Date.now(),
  );
  start.setHours(9, 0, 0, 0);

  const end = new Date(start);
  end.setHours(10, 0, 0, 0);

  return {
    title: "",
    type: "RECEPCION",
    status: "PROGRAMADA",
    start: start.toISOString(),
    end: end.toISOString(),
    client: "",
    vehicle: "",
    responsible: "",
    mechanicId: "",
    bayId: "",
    liftId: "",
    estimatedHours: 1,
    notes: "",
  };
}


function resourceName(
  items,
  resourceId,
) {
  return (
    items.find(
      (item) =>
        item.id === resourceId,
    )?.name || "Sin asignar"
  );
}


function EventCard({
  event,
  resources,
  compact = false,
  onClick,
  draggable = false,
  onDragStart,
}) {
  const type =
    typeInfo(event.type);
  const status =
    statusInfo(event.status);

  return (
    <Box
      component="button"
      type="button"
      draggable={draggable}
      onDragStart={(dragEvent) =>
        onDragStart?.(
          dragEvent,
          event,
        )
      }
      onClick={() =>
        onClick(event)
      }
      sx={{
        width: "100%",
        border: 0,
        p: compact
          ? 0.65
          : 1,
        borderRadius: 1.4,
        bgcolor:
          `${type.color}.main`,
        color:
          `${type.color}.contrastText`,
        cursor: draggable
          ? "grab"
          : "pointer",
        textAlign: "left",
        font: "inherit",
        opacity:
          event.status ===
          "COMPLETADA"
            ? 0.72
            : 1,
        "&:hover": {
          filter:
            "brightness(1.08)",
        },
        "&:active": {
          cursor: draggable
            ? "grabbing"
            : "pointer",
        },
      }}
    >
      <Typography
        variant="caption"
        noWrap
        sx={{
          display: "block",
          fontWeight: 850,
        }}
      >
        {time(event.start)} ·{" "}
        {event.title}
      </Typography>

      {!compact && (
        <>
          <Typography
            variant="caption"
            noWrap
            sx={{
              display: "block",
              mt: 0.35,
              opacity: 0.9,
            }}
          >
            {event.vehicle ||
              event.client ||
              resourceName(
                resources.mechanics,
                event.mechanicId,
              )}
          </Typography>

          <Chip
            size="small"
            label={status.label}
            sx={{
              mt: 0.65,
              height: 20,
              bgcolor:
                "rgba(255,255,255,.18)",
              color: "inherit",
            }}
          />
        </>
      )}
    </Box>
  );
}


function CapacityBar({
  label,
  used,
  total,
  helper,
}) {
  const percentage =
    total > 0
      ? Math.min(
          100,
          Math.round(
            (used / total) * 100,
          ),
        )
      : 0;

  const tone =
    percentage >= 100
      ? "error.main"
      : percentage >= 80
        ? "warning.main"
        : "success.main";

  return (
    <Box>
      <Stack
        direction="row"
        sx={{
          alignItems: "center",
          justifyContent:
            "space-between",
          gap: 1,
          mb: 0.6,
        }}
      >
        <Box>
          <Typography
            variant="body2"
            sx={{ fontWeight: 750 }}
          >
            {label}
          </Typography>

          <Typography
            variant="caption"
            color="text.secondary"
          >
            {helper}
          </Typography>
        </Box>

        <Typography
          variant="body2"
          sx={{
            fontWeight: 850,
          }}
        >
          {percentage}%
        </Typography>
      </Stack>

      <Box
        sx={{
          height: 9,
          borderRadius: 999,
          bgcolor: "action.hover",
          overflow: "hidden",
        }}
      >
        <Box
          sx={{
            width: `${percentage}%`,
            height: "100%",
            bgcolor: tone,
            borderRadius: 999,
            transition:
              "width 180ms ease",
          }}
        />
      </Box>
    </Box>
  );
}


export default function AgendaPage() {
  const { usuario } =
    useAuth();

  const identity =
    usuario?.id ||
    usuario?.correo ||
    usuario?.email ||
    userDisplayName(
      usuario,
      "usuario",
    );

  const [events, setEvents] =
    useState([]);
  const [
    resources,
    setResources,
  ] = useState(
    DEFAULT_RESOURCES,
  );
  const [
    settings,
    setSettings,
  ] = useState(
    DEFAULT_SETTINGS,
  );
  const [cursor, setCursor] =
    useState(new Date());
  const [view, setView] =
    useState("month");
  const [
    operationView,
    setOperationView,
  ] = useState("calendar");
  const [
    dialogOpen,
    setDialogOpen,
  ] = useState(false);
  const [
    resourcesOpen,
    setResourcesOpen,
  ] = useState(false);
  const [editing, setEditing] =
    useState(null);
  const [form, setForm] =
    useState(
      emptyEvent(new Date()),
    );
  const [
    formError,
    setFormError,
  ] = useState("");
  const [
    mechanicFilter,
    setMechanicFilter,
  ] = useState("ALL");
  const [
    notice,
    setNotice,
  ] = useState({
    open: false,
    message: "",
  });


  const hydratedRef = useRef(false);
  const saveTimerRef = useRef(null);

  useEffect(() => {
    let active = true;
    hydratedRef.current = false;
    loadSchedulingState()
      .then((state) => {
        if (!active) return;
        setEvents(state.events || []);
        setResources(state.resources || DEFAULT_RESOURCES);
        setSettings(state.settings || DEFAULT_SETTINGS);
        hydratedRef.current = true;
      })
      .catch(() => {
        setNotice({ open: true, message: "No fue posible cargar la programación central." });
      });
    return () => { active = false; };
  }, [identity]);

  useEffect(() => {
    if (!hydratedRef.current) return undefined;
    clearTimeout(saveTimerRef.current);
    saveTimerRef.current = setTimeout(() => {
      saveSchedulingState({ events, resources, settings })
        .then((state) => {
          setEvents(state.events || []);
          setResources(state.resources || DEFAULT_RESOURCES);
          setSettings(state.settings || DEFAULT_SETTINGS);
        })
        .catch((error) => {
          const detail = error?.response?.data?.error?.message || error?.response?.data?.detail;
          setNotice({ open: true, message: typeof detail === "string" ? detail : "No fue posible sincronizar la programación." });
        });
    }, 700);
    return () => clearTimeout(saveTimerRef.current);
  }, [events, resources, settings]);


  const ordered = useMemo(
    () =>
      [...events].sort(
        (first, second) =>
          new Date(first.start) -
          new Date(second.start),
      ),
    [events],
  );

  const filteredEvents =
    useMemo(
      () =>
        mechanicFilter ===
        "ALL"
          ? ordered
          : ordered.filter(
              (event) =>
                event.mechanicId ===
                mechanicFilter,
            ),
      [
        mechanicFilter,
        ordered,
      ],
    );

  const byDate = useMemo(
    () =>
      filteredEvents.reduce(
        (result, event) => {
          const key =
            dateKey(event.start);
          result[key] ||= [];
          result[key].push(
            event,
          );
          return result;
        },
        {},
      ),
    [filteredEvents],
  );

  const selectedEvents =
    byDate[dateKey(cursor)] ||
    [];

  const upcoming =
    filteredEvents.filter(
      (event) =>
        new Date(event.end) >=
        new Date(),
    );

  const mechanics =
    resources.mechanics.filter(
      (item) => item.active,
    );

  const week = weekDays(cursor);

  const weeklyEvents =
    filteredEvents.filter(
      (event) => {
        const eventDate =
          startOfDay(event.start);
        const start =
          startOfWeek(cursor);
        const end = addDays(
          start,
          7,
        );

        return (
          eventDate >= start &&
          eventDate < end
        );
      },
    );

  const soldHours =
    weeklyEvents.reduce(
      (total, event) =>
        total +
        (Number(
          event.estimatedHours,
        ) ||
          durationHours(event)),
      0,
    );

  const availableHours =
    mechanics.length *
    Number(
      settings.capacityHoursPerMechanic ||
        8,
    ) *
    5;

  const activeWork =
    upcoming.filter(
      (event) =>
        event.status ===
          "EN_PROCESO" ||
        event.status ===
          "CONFIRMADA",
    ).length;

  const delayed =
    filteredEvents.filter(
      (event) => {
        if (
          event.status ===
          "COMPLETADA"
        ) {
          return false;
        }

        return (
          event.status ===
            "ATRASADA" ||
          new Date(event.end) <
            new Date()
        );
      },
    ).length;

  function openNew(date) {
    setEditing(null);
    setForm(emptyEvent(date));
    setFormError("");
    setDialogOpen(true);
  }

  function openEdit(event) {
    setEditing(event);
    setForm({
      ...emptyEvent(
        event.start,
      ),
      ...event,
    });
    setFormError("");
    setDialogOpen(true);
  }

  function save() {
    if (!form.title.trim()) {
      setFormError(
        "Ingresa un título para la actividad.",
      );
      return;
    }

    const start =
      new Date(form.start);
    const end =
      new Date(form.end);

    if (
      Number.isNaN(
        start.getTime(),
      ) ||
      Number.isNaN(
        end.getTime(),
      ) ||
      end <= start
    ) {
      setFormError(
        "El término debe ser posterior al inicio.",
      );
      return;
    }

    const normalized = {
      ...form,
      title:
        form.title.trim(),
      start:
        start.toISOString(),
      end: end.toISOString(),
      estimatedHours:
        Number(
          form.estimatedHours,
        ) || 1,
      updatedAt:
        new Date().toISOString(),
    };

    if (editing) {
      setEvents((current) =>
        current.map((event) =>
          event.id === editing.id
            ? {
                ...normalized,
                id: editing.id,
                createdAt:
                  editing.createdAt,
              }
            : event,
        ),
      );
    } else {
      setEvents((current) => [
        ...current,
        {
          ...normalized,
          id: newAgendaId(),
          createdAt:
            new Date().toISOString(),
        },
      ]);
    }

    setDialogOpen(false);
    setNotice({
      open: true,
      message: editing
        ? "Actividad actualizada."
        : "Actividad creada.",
    });
  }

  function remove() {
    if (
      !editing ||
      !window.confirm(
        "¿Eliminar esta actividad?",
      )
    ) {
      return;
    }

    setEvents((current) =>
      current.filter(
        (event) =>
          event.id !==
          editing.id,
      ),
    );

    setDialogOpen(false);
    setNotice({
      open: true,
      message:
        "Actividad eliminada.",
    });
  }

  function movePeriod(amount) {
    if (view === "month") {
      setCursor((current) =>
        addMonths(
          current,
          amount,
        ),
      );
    } else if (
      view === "week"
    ) {
      setCursor((current) =>
        addDays(
          current,
          amount * 7,
        ),
      );
    } else {
      setCursor((current) =>
        addDays(
          current,
          amount,
        ),
      );
    }
  }

  function dragStart(
    dragEvent,
    event,
  ) {
    dragEvent.dataTransfer.setData(
      "text/sgg-agenda-event",
      event.id,
    );
    dragEvent.dataTransfer.effectAllowed =
      "move";
  }

  function dropOnDay(
    dropEvent,
    day,
    mechanicId = null,
  ) {
    dropEvent.preventDefault();

    const eventId =
      dropEvent.dataTransfer.getData(
        "text/sgg-agenda-event",
      );

    if (!eventId) {
      return;
    }

    setEvents((current) =>
      current.map((event) => {
        if (
          event.id !== eventId
        ) {
          return event;
        }

        const originalStart =
          new Date(event.start);
        const originalEnd =
          new Date(event.end);
        const duration =
          originalEnd -
          originalStart;

        const nextStart =
          new Date(day);
        nextStart.setHours(
          originalStart.getHours(),
          originalStart.getMinutes(),
          0,
          0,
        );

        return {
          ...event,
          start:
            nextStart.toISOString(),
          end: new Date(
            nextStart.getTime() +
              duration,
          ).toISOString(),
          mechanicId:
            mechanicId ??
            event.mechanicId,
          updatedAt:
            new Date().toISOString(),
        };
      }),
    );

    setNotice({
      open: true,
      message:
        "Actividad reprogramada.",
    });
  }

  function addResource(
    resourceType,
  ) {
    const singular =
      resourceType ===
      "mechanics"
        ? "Mecánico"
        : resourceType ===
            "bays"
          ? "Bahía"
          : "Elevador";

    const name =
      window.prompt(
        `Nombre del ${singular.toLowerCase()}:`,
      );

    if (!name?.trim()) {
      return;
    }

    setResources((current) => ({
      ...current,
      [resourceType]: [
        ...current[resourceType],
        {
          id: newAgendaId(
            resourceType,
          ),
          name: name.trim(),
          active: true,
        },
      ],
    }));
  }

  function toggleResource(
    resourceType,
    resourceId,
  ) {
    setResources((current) => ({
      ...current,
      [resourceType]:
        current[
          resourceType
        ].map((item) =>
          item.id === resourceId
            ? {
                ...item,
                active:
                  !item.active,
              }
            : item,
        ),
    }));
  }

  const period =
    view === "month"
      ? cursor.toLocaleDateString(
          "es-CL",
          {
            month: "long",
            year: "numeric",
          },
        )
      : view === "week"
        ? `Semana del ${startOfWeek(
            cursor,
          ).toLocaleDateString(
            "es-CL",
            {
              day: "2-digit",
              month: "short",
            },
          )}`
        : cursor.toLocaleDateString(
            "es-CL",
            {
              weekday: "long",
              day: "2-digit",
              month: "long",
              year: "numeric",
            },
          );

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Programación Enterprise"
        title="Planificación del taller"
        subtitle={
          "Coordina agenda, mecánicos, bahías, elevadores y capacidad operativa desde un único tablero."
        }
        actions={
          <Stack
            direction={{
              xs: "column",
              sm: "row",
            }}
            sx={{ gap: 1 }}
          >
            <Button
              variant="outlined"
              startIcon={
                <BuildIcon />
              }
              onClick={() =>
                setResourcesOpen(
                  true,
                )
              }
            >
              Recursos
            </Button>

            <Button
              variant="contained"
              startIcon={<AddIcon />}
              onClick={() =>
                openNew(cursor)
              }
            >
              Nueva actividad
            </Button>
          </Stack>
        }
      />

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: {
            xs: "1fr",
            sm:
              "repeat(2, minmax(0,1fr))",
            xl:
              "repeat(4, minmax(0,1fr))",
          },
          gap: 2,
          mb: 2.5,
        }}
      >
        {[
          [
            "Carga semanal",
            `${Math.round(
              soldHours,
            )} h`,
            `${availableHours} h disponibles`,
            "primary",
            <AssignmentIcon />,
          ],
          [
            "Trabajo activo",
            activeWork,
            "Confirmadas o en proceso",
            "warning",
            <BuildIcon />,
          ],
          [
            "Mecánicos activos",
            mechanics.length,
            "Recursos disponibles",
            "info",
            <PeopleIcon />,
          ],
          [
            "Actividades atrasadas",
            delayed,
            "Requieren atención",
            delayed > 0
              ? "error"
              : "success",
            <EventAvailableIcon />,
          ],
        ].map(
          ([
            title,
            value,
            helper,
            color,
            icon,
          ]) => (
            <Card key={title}>
              <CardContent>
                <Stack
                  direction="row"
                  sx={{
                    alignItems:
                      "center",
                    justifyContent:
                      "space-between",
                    gap: 1.5,
                  }}
                >
                  <Box>
                    <Typography
                      variant="body2"
                      color="text.secondary"
                      sx={{
                        fontWeight: 700,
                      }}
                    >
                      {title}
                    </Typography>

                    <Typography
                      variant="h4"
                      sx={{
                        mt: 0.4,
                        fontWeight: 900,
                      }}
                    >
                      {value}
                    </Typography>

                    <Typography
                      variant="caption"
                      color="text.secondary"
                    >
                      {helper}
                    </Typography>
                  </Box>

                  <Box
                    sx={{
                      width: 46,
                      height: 46,
                      display: "grid",
                      placeItems:
                        "center",
                      borderRadius: 2,
                      bgcolor:
                        `${color}.main`,
                      color:
                        `${color}.contrastText`,
                    }}
                  >
                    {icon}
                  </Box>
                </Stack>
              </CardContent>
            </Card>
          ),
        )}
      </Box>

      <Box
        sx={{
          display: "grid",
          gridTemplateColumns: {
            xs: "1fr",
            xl:
              "minmax(0, 1.7fr) minmax(320px, .7fr)",
          },
          gap: 2.5,
        }}
      >
        <Card>
          <CardContent>
            <Tabs
              value={operationView}
              onChange={(
                _event,
                next,
              ) =>
                setOperationView(
                  next,
                )
              }
              variant="scrollable"
              allowScrollButtonsMobile
              sx={{ mb: 2 }}
            >
              <Tab
                value="calendar"
                label="Calendario"
              />
              <Tab
                value="resources"
                label="Por mecánico"
              />
              <Tab
                value="timeline"
                label="Timeline"
              />
            </Tabs>

            <Stack
              direction={{
                xs: "column",
                lg: "row",
              }}
              sx={{
                alignItems: {
                  xs: "stretch",
                  lg: "center",
                },
                justifyContent:
                  "space-between",
                gap: 2,
                mb: 2,
              }}
            >
              <Stack
                direction="row"
                sx={{
                  alignItems:
                    "center",
                  gap: 1,
                  flexWrap: "wrap",
                }}
              >
                <Tooltip title="Anterior">
                  <IconButton
                    onClick={() =>
                      movePeriod(-1)
                    }
                  >
                    <ChevronLeftIcon />
                  </IconButton>
                </Tooltip>

                <Tooltip title="Siguiente">
                  <IconButton
                    onClick={() =>
                      movePeriod(1)
                    }
                  >
                    <ChevronRightIcon />
                  </IconButton>
                </Tooltip>

                <Button
                  variant="outlined"
                  startIcon={
                    <TodayIcon />
                  }
                  onClick={() =>
                    setCursor(
                      new Date(),
                    )
                  }
                >
                  Hoy
                </Button>

                <Typography
                  variant="h6"
                  sx={{
                    ml: 1,
                    textTransform:
                      "capitalize",
                  }}
                >
                  {period}
                </Typography>
              </Stack>

              <Stack
                direction={{
                  xs: "column",
                  sm: "row",
                }}
                sx={{
                  gap: 1,
                  alignItems: {
                    sm: "center",
                  },
                }}
              >
                <FormControl
                  size="small"
                  sx={{
                    minWidth: 185,
                  }}
                >
                  <InputLabel>
                    Mecánico
                  </InputLabel>

                  <Select
                    label="Mecánico"
                    value={
                      mechanicFilter
                    }
                    onChange={(
                      event,
                    ) =>
                      setMechanicFilter(
                        event.target
                          .value,
                      )
                    }
                  >
                    <MenuItem value="ALL">
                      Todos
                    </MenuItem>

                    {mechanics.map(
                      (mechanic) => (
                        <MenuItem
                          key={
                            mechanic.id
                          }
                          value={
                            mechanic.id
                          }
                        >
                          {
                            mechanic.name
                          }
                        </MenuItem>
                      ),
                    )}
                  </Select>
                </FormControl>

                {operationView ===
                  "calendar" && (
                  <ButtonGroup aria-label="Vista de agenda">
                    {[
                      [
                        "month",
                        "Mes",
                      ],
                      [
                        "week",
                        "Semana",
                      ],
                      ["day", "Día"],
                    ].map(
                      ([
                        value,
                        label,
                      ]) => (
                        <Button
                          key={value}
                          variant={
                            view ===
                            value
                              ? "contained"
                              : "outlined"
                          }
                          onClick={() =>
                            setView(
                              value,
                            )
                          }
                        >
                          {label}
                        </Button>
                      ),
                    )}
                  </ButtonGroup>
                )}
              </Stack>
            </Stack>

            {operationView ===
              "calendar" && (
              <>
                {view ===
                  "month" && (
                  <Box
                    sx={{
                      overflowX:
                        "auto",
                      border: 1,
                      borderColor:
                        "divider",
                      borderRadius: 2,
                    }}
                  >
                    <Box
                      sx={{
                        minWidth: 900,
                      }}
                    >
                      <Box
                        sx={{
                          display: "grid",
                          gridTemplateColumns:
                            "repeat(7,minmax(0,1fr))",
                          borderBottom: 1,
                          borderColor:
                            "divider",
                        }}
                      >
                        {WEEKDAYS.map(
                          (
                            weekday,
                          ) => (
                            <Typography
                              key={
                                weekday
                              }
                              variant="overline"
                              sx={{
                                py: 1,
                                textAlign:
                                  "center",
                                fontWeight: 850,
                              }}
                              color="text.secondary"
                            >
                              {
                                weekday
                              }
                            </Typography>
                          ),
                        )}
                      </Box>

                      <Box
                        sx={{
                          display: "grid",
                          gridTemplateColumns:
                            "repeat(7,minmax(0,1fr))",
                        }}
                      >
                        {monthDays(
                          cursor,
                        ).map(
                          (day) => {
                            const key =
                              dateKey(
                                day,
                              );
                            const dayEvents =
                              byDate[
                                key
                              ] || [];
                            const current =
                              day.getMonth() ===
                              cursor.getMonth();

                            return (
                              <Box
                                key={
                                  key
                                }
                                onDragOver={(
                                  event,
                                ) =>
                                  event.preventDefault()
                                }
                                onDrop={(
                                  event,
                                ) =>
                                  dropOnDay(
                                    event,
                                    day,
                                  )
                                }
                                sx={{
                                  minHeight: 138,
                                  p: 0.75,
                                  borderRight: 1,
                                  borderBottom: 1,
                                  borderColor:
                                    "divider",
                                  opacity:
                                    current
                                      ? 1
                                      : 0.5,
                                  bgcolor:
                                    "background.paper",
                                  "&:hover": {
                                    bgcolor:
                                      "action.hover",
                                  },
                                }}
                              >
                                <Button
                                  onClick={() =>
                                    openNew(
                                      day,
                                    )
                                  }
                                  size="small"
                                  sx={{
                                    minWidth: 32,
                                    fontWeight: 850,
                                  }}
                                >
                                  {day.getDate()}
                                </Button>

                                <Stack
                                  sx={{
                                    gap: 0.45,
                                  }}
                                >
                                  {dayEvents
                                    .slice(
                                      0,
                                      3,
                                    )
                                    .map(
                                      (
                                        event,
                                      ) => (
                                        <EventCard
                                          key={
                                            event.id
                                          }
                                          event={
                                            event
                                          }
                                          resources={
                                            resources
                                          }
                                          compact
                                          draggable
                                          onDragStart={
                                            dragStart
                                          }
                                          onClick={
                                            openEdit
                                          }
                                        />
                                      ),
                                    )}

                                  {dayEvents.length >
                                    3 && (
                                    <Typography
                                      variant="caption"
                                      color="primary.light"
                                    >
                                      +
                                      {dayEvents.length -
                                        3}{" "}
                                      actividades
                                    </Typography>
                                  )}
                                </Stack>
                              </Box>
                            );
                          },
                        )}
                      </Box>
                    </Box>
                  </Box>
                )}

                {view ===
                  "week" && (
                  <Box
                    sx={{
                      display: "grid",
                      gridTemplateColumns: {
                        xs: "1fr",
                        lg:
                          "repeat(7,minmax(0,1fr))",
                      },
                      gap: 1,
                    }}
                  >
                    {week.map(
                      (day) => {
                        const dayEvents =
                          byDate[
                            dateKey(
                              day,
                            )
                          ] || [];

                        return (
                          <Box
                            key={dateKey(
                              day,
                            )}
                            onDragOver={(
                              event,
                            ) =>
                              event.preventDefault()
                            }
                            onDrop={(
                              event,
                            ) =>
                              dropOnDay(
                                event,
                                day,
                              )
                            }
                            sx={{
                              minHeight: 320,
                              p: 1.25,
                              border: 1,
                              borderColor:
                                "divider",
                              borderRadius: 2,
                            }}
                          >
                            <Stack
                              direction="row"
                              sx={{
                                alignItems:
                                  "center",
                                justifyContent:
                                  "space-between",
                                gap: 1,
                                mb: 1,
                              }}
                            >
                              <Box>
                                <Typography
                                  sx={{
                                    fontWeight: 850,
                                    textTransform:
                                      "capitalize",
                                  }}
                                >
                                  {day.toLocaleDateString(
                                    "es-CL",
                                    {
                                      weekday:
                                        "short",
                                      day: "2-digit",
                                    },
                                  )}
                                </Typography>

                                <Typography
                                  variant="caption"
                                  color="text.secondary"
                                >
                                  {
                                    dayEvents.length
                                  }{" "}
                                  actividad(es)
                                </Typography>
                              </Box>

                              <IconButton
                                size="small"
                                onClick={() =>
                                  openNew(
                                    day,
                                  )
                                }
                              >
                                <AddIcon fontSize="small" />
                              </IconButton>
                            </Stack>

                            <Stack
                              sx={{
                                gap: 0.7,
                              }}
                            >
                              {dayEvents.map(
                                (
                                  event,
                                ) => (
                                  <EventCard
                                    key={
                                      event.id
                                    }
                                    event={
                                      event
                                    }
                                    resources={
                                      resources
                                    }
                                    draggable
                                    onDragStart={
                                      dragStart
                                    }
                                    onClick={
                                      openEdit
                                    }
                                  />
                                ),
                              )}

                              {!dayEvents.length && (
                                <Typography
                                  variant="body2"
                                  color="text.disabled"
                                  sx={{
                                    py: 3,
                                    textAlign:
                                      "center",
                                  }}
                                >
                                  Sin actividades
                                </Typography>
                              )}
                            </Stack>
                          </Box>
                        );
                      },
                    )}
                  </Box>
                )}

                {view ===
                  "day" && (
                  <Stack
                    sx={{ gap: 1.25 }}
                  >
                    {!selectedEvents.length && (
                      <Alert severity="info">
                        No hay actividades
                        para este día.
                      </Alert>
                    )}

                    {selectedEvents.map(
                      (event) => {
                        const type =
                          typeInfo(
                            event.type,
                          );
                        const status =
                          statusInfo(
                            event.status,
                          );

                        return (
                          <Card
                            key={
                              event.id
                            }
                            variant="outlined"
                          >
                            <CardContent>
                              <Stack
                                direction={{
                                  xs: "column",
                                  md: "row",
                                }}
                                sx={{
                                  alignItems: {
                                    xs: "stretch",
                                    md: "center",
                                  },
                                  justifyContent:
                                    "space-between",
                                  gap: 2,
                                }}
                              >
                                <Stack
                                  direction="row"
                                  sx={{
                                    alignItems:
                                      "flex-start",
                                    gap: 1.5,
                                  }}
                                >
                                  <Box
                                    sx={{
                                      width: 46,
                                      height: 46,
                                      display:
                                        "grid",
                                      placeItems:
                                        "center",
                                      borderRadius: 2,
                                      bgcolor:
                                        `${type.color}.main`,
                                      color:
                                        `${type.color}.contrastText`,
                                      flexShrink: 0,
                                    }}
                                  >
                                    <DirectionsCarIcon />
                                  </Box>

                                  <Box>
                                    <Stack
                                      direction="row"
                                      sx={{
                                        alignItems:
                                          "center",
                                        gap: 1,
                                        flexWrap:
                                          "wrap",
                                      }}
                                    >
                                      <Typography variant="h6">
                                        {
                                          event.title
                                        }
                                      </Typography>

                                      <Chip
                                        size="small"
                                        color={
                                          status.color
                                        }
                                        label={
                                          status.label
                                        }
                                      />
                                    </Stack>

                                    <Typography
                                      color="text.secondary"
                                      sx={{
                                        mt: 0.35,
                                      }}
                                    >
                                      {time(
                                        event.start,
                                      )}{" "}
                                      –{" "}
                                      {time(
                                        event.end,
                                      )}
                                      {event.vehicle
                                        ? ` · ${event.vehicle}`
                                        : ""}
                                    </Typography>

                                    <Typography
                                      variant="body2"
                                      color="text.secondary"
                                      sx={{
                                        mt: 0.7,
                                      }}
                                    >
                                      {
                                        resourceName(
                                          resources.mechanics,
                                          event.mechanicId,
                                        )
                                      }{" "}
                                      ·{" "}
                                      {
                                        resourceName(
                                          resources.bays,
                                          event.bayId,
                                        )
                                      }{" "}
                                      ·{" "}
                                      {
                                        resourceName(
                                          resources.lifts,
                                          event.liftId,
                                        )
                                      }
                                    </Typography>
                                  </Box>
                                </Stack>

                                <Button
                                  variant="outlined"
                                  onClick={() =>
                                    openEdit(
                                      event,
                                    )
                                  }
                                >
                                  Editar
                                </Button>
                              </Stack>
                            </CardContent>
                          </Card>
                        );
                      },
                    )}
                  </Stack>
                )}
              </>
            )}

            {operationView ===
              "resources" && (
              <Box
                sx={{
                  overflowX: "auto",
                }}
              >
                <Box
                  sx={{
                    minWidth: 960,
                    display: "grid",
                    gridTemplateColumns:
                      `180px repeat(${week.length}, minmax(125px,1fr))`,
                    border: 1,
                    borderColor:
                      "divider",
                    borderRadius: 2,
                    overflow: "hidden",
                  }}
                >
                  <Box
                    sx={{
                      p: 1.25,
                      bgcolor:
                        "action.hover",
                      borderRight: 1,
                      borderBottom: 1,
                      borderColor:
                        "divider",
                      fontWeight: 850,
                    }}
                  >
                    Mecánico
                  </Box>

                  {week.map(
                    (day) => (
                      <Box
                        key={dateKey(
                          day,
                        )}
                        sx={{
                          p: 1.25,
                          bgcolor:
                            "action.hover",
                          borderRight: 1,
                          borderBottom: 1,
                          borderColor:
                            "divider",
                          textAlign:
                            "center",
                        }}
                      >
                        <Typography
                          variant="body2"
                          sx={{
                            fontWeight: 850,
                            textTransform:
                              "capitalize",
                          }}
                        >
                          {day.toLocaleDateString(
                            "es-CL",
                            {
                              weekday:
                                "short",
                              day: "2-digit",
                            },
                          )}
                        </Typography>
                      </Box>
                    ),
                  )}

                  {mechanics.map(
                    (mechanic) => (
                      <>
                        <Box
                          key={`${mechanic.id}-name`}
                          sx={{
                            p: 1.25,
                            borderRight: 1,
                            borderBottom: 1,
                            borderColor:
                              "divider",
                          }}
                        >
                          <Typography
                            sx={{
                              fontWeight: 800,
                            }}
                          >
                            {
                              mechanic.name
                            }
                          </Typography>

                          <Typography
                            variant="caption"
                            color="text.secondary"
                          >
                            {
                              weeklyEvents.filter(
                                (
                                  event,
                                ) =>
                                  event.mechanicId ===
                                  mechanic.id,
                              ).length
                            }{" "}
                            actividades
                          </Typography>
                        </Box>

                        {week.map(
                          (day) => {
                            const cellEvents =
                              filteredEvents.filter(
                                (
                                  event,
                                ) =>
                                  event.mechanicId ===
                                    mechanic.id &&
                                  dateKey(
                                    event.start,
                                  ) ===
                                    dateKey(
                                      day,
                                    ),
                              );

                            return (
                              <Box
                                key={`${mechanic.id}-${dateKey(
                                  day,
                                )}`}
                                onDragOver={(
                                  event,
                                ) =>
                                  event.preventDefault()
                                }
                                onDrop={(
                                  event,
                                ) =>
                                  dropOnDay(
                                    event,
                                    day,
                                    mechanic.id,
                                  )
                                }
                                sx={{
                                  minHeight: 118,
                                  p: 0.7,
                                  borderRight: 1,
                                  borderBottom: 1,
                                  borderColor:
                                    "divider",
                                  bgcolor:
                                    "background.paper",
                                  "&:hover": {
                                    bgcolor:
                                      "action.hover",
                                  },
                                }}
                              >
                                <Stack
                                  sx={{
                                    gap: 0.5,
                                  }}
                                >
                                  {cellEvents.map(
                                    (
                                      event,
                                    ) => (
                                      <EventCard
                                        key={
                                          event.id
                                        }
                                        event={
                                          event
                                        }
                                        resources={
                                          resources
                                        }
                                        compact
                                        draggable
                                        onDragStart={
                                          dragStart
                                        }
                                        onClick={
                                          openEdit
                                        }
                                      />
                                    ),
                                  )}
                                </Stack>
                              </Box>
                            );
                          },
                        )}
                      </>
                    ),
                  )}
                </Box>
              </Box>
            )}

            {operationView ===
              "timeline" && (
              <Box
                sx={{
                  overflowX: "auto",
                }}
              >
                <Box
                  sx={{
                    minWidth: 920,
                  }}
                >
                  {Array.from(
                    {
                      length:
                        settings.workdayEnd -
                        settings.workdayStart,
                    },
                    (_, index) =>
                      settings.workdayStart +
                      index,
                  ).map((hour) => {
                    const eventsAtHour =
                      selectedEvents.filter(
                        (event) =>
                          new Date(
                            event.start,
                          ).getHours() ===
                          hour,
                      );

                    return (
                      <Stack
                        key={hour}
                        direction="row"
                        sx={{
                          minHeight: 72,
                          borderBottom: 1,
                          borderColor:
                            "divider",
                        }}
                      >
                        <Box
                          sx={{
                            width: 80,
                            p: 1.25,
                            borderRight: 1,
                            borderColor:
                              "divider",
                            color:
                              "text.secondary",
                            fontWeight: 800,
                            flexShrink: 0,
                          }}
                        >
                          {String(
                            hour,
                          ).padStart(
                            2,
                            "0",
                          )}
                          :00
                        </Box>

                        <Stack
                          direction="row"
                          sx={{
                            flex: 1,
                            p: 0.75,
                            gap: 0.75,
                            alignItems:
                              "stretch",
                          }}
                        >
                          {eventsAtHour.map(
                            (event) => (
                              <Box
                                key={
                                  event.id
                                }
                                sx={{
                                  width: 250,
                                  flexShrink: 0,
                                }}
                              >
                                <EventCard
                                  event={
                                    event
                                  }
                                  resources={
                                    resources
                                  }
                                  draggable
                                  onDragStart={
                                    dragStart
                                  }
                                  onClick={
                                    openEdit
                                  }
                                />
                              </Box>
                            ),
                          )}

                          {!eventsAtHour.length && (
                            <Typography
                              variant="body2"
                              color="text.disabled"
                              sx={{
                                p: 1,
                              }}
                            >
                              Disponible
                            </Typography>
                          )}
                        </Stack>
                      </Stack>
                    );
                  })}
                </Box>
              </Box>
            )}

            <Stack
              direction="row"
              sx={{
                gap: 1,
                flexWrap: "wrap",
                mt: 2,
              }}
            >
              {TYPES.map(
                ([
                  code,
                  label,
                  color,
                ]) => (
                  <Chip
                    key={code}
                    size="small"
                    color={color}
                    label={label}
                  />
                ),
              )}
            </Stack>
          </CardContent>
        </Card>

        <Stack sx={{ gap: 2.5 }}>
          <Card>
            <CardContent>
              <Typography variant="h6">
                Capacidad del taller
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{ mt: 0.35 }}
              >
                Ocupación estimada de la
                semana seleccionada.
              </Typography>

              <Stack
                sx={{
                  gap: 2,
                  mt: 2,
                }}
              >
                <CapacityBar
                  label="Horas comprometidas"
                  used={soldHours}
                  total={
                    availableHours
                  }
                  helper={`${Math.round(
                    soldHours,
                  )} de ${availableHours} horas`}
                />

                <CapacityBar
                  label="Mecánicos con carga"
                  used={
                    new Set(
                      weeklyEvents
                        .map(
                          (event) =>
                            event.mechanicId,
                        )
                        .filter(Boolean),
                    ).size
                  }
                  total={
                    mechanics.length
                  }
                  helper={`${mechanics.length} mecánicos activos`}
                />

                <CapacityBar
                  label="Bahías utilizadas"
                  used={
                    new Set(
                      weeklyEvents
                        .map(
                          (event) =>
                            event.bayId,
                        )
                        .filter(Boolean),
                    ).size
                  }
                  total={
                    resources.bays.filter(
                      (item) =>
                        item.active,
                    ).length
                  }
                  helper="Ocupación semanal"
                />
              </Stack>
            </CardContent>
          </Card>

          <Card>
            <CardContent>
              <Typography variant="h6">
                Próximas actividades
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{
                  mt: 0.35,
                  mb: 2,
                }}
              >
                Prioridades inmediatas del
                taller.
              </Typography>

              <Stack
                sx={{ gap: 1 }}
              >
                {upcoming
                  .slice(0, 6)
                  .map((event) => (
                    <Card
                      key={event.id}
                      variant="outlined"
                      sx={{
                        boxShadow:
                          "none",
                        cursor:
                          "pointer",
                      }}
                      onClick={() =>
                        openEdit(event)
                      }
                    >
                      <CardContent
                        sx={{
                          py:
                            "12px !important",
                        }}
                      >
                        <Stack
                          direction="row"
                          sx={{
                            alignItems:
                              "center",
                            justifyContent:
                              "space-between",
                            gap: 1,
                          }}
                        >
                          <Box
                            sx={{
                              minWidth: 0,
                            }}
                          >
                            <Typography
                              noWrap
                              sx={{
                                fontWeight: 800,
                              }}
                            >
                              {
                                event.title
                              }
                            </Typography>

                            <Typography
                              variant="caption"
                              color="text.secondary"
                            >
                              {new Date(
                                event.start,
                              ).toLocaleDateString(
                                "es-CL",
                                {
                                  day: "2-digit",
                                  month:
                                    "short",
                                },
                              )}{" "}
                              ·{" "}
                              {time(
                                event.start,
                              )}
                            </Typography>
                          </Box>

                          <Chip
                            size="small"
                            color={
                              statusInfo(
                                event.status,
                              ).color
                            }
                            label={
                              statusInfo(
                                event.status,
                              ).label
                            }
                          />
                        </Stack>
                      </CardContent>
                    </Card>
                  ))}

                {!upcoming.length && (
                  <Typography
                    variant="body2"
                    color="text.secondary"
                  >
                    No hay actividades
                    próximas.
                  </Typography>
                )}
              </Stack>
            </CardContent>
          </Card>

          <Alert severity="info">
            Arrastra una actividad para
            cambiarla de día o asignarla a
            otro mecánico.
          </Alert>
        </Stack>
      </Box>

      <Dialog
        open={dialogOpen}
        onClose={() =>
          setDialogOpen(false)
        }
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          {editing
            ? "Editar actividad"
            : "Nueva actividad"}
        </DialogTitle>

        <DialogContent>
          <Stack
            sx={{
              gap: 2,
              pt: 1,
            }}
          >
            <TextField
              autoFocus
              label="Título de la actividad"
              value={form.title}
              onChange={(event) =>
                setForm(
                  (current) => ({
                    ...current,
                    title:
                      event.target
                        .value,
                  }),
                )
              }
              error={Boolean(
                formError,
              )}
              helperText={
                formError ||
                "Ej.: Diagnóstico camión ABCD12"
              }
            />

            <Stack
              direction={{
                xs: "column",
                md: "row",
              }}
              sx={{ gap: 2 }}
            >
              <FormControl fullWidth>
                <InputLabel>
                  Tipo
                </InputLabel>

                <Select
                  label="Tipo"
                  value={form.type}
                  onChange={(
                    event,
                  ) =>
                    setForm(
                      (current) => ({
                        ...current,
                        type:
                          event.target
                            .value,
                      }),
                    )
                  }
                >
                  {TYPES.map(
                    ([
                      code,
                      label,
                    ]) => (
                      <MenuItem
                        key={code}
                        value={code}
                      >
                        {label}
                      </MenuItem>
                    ),
                  )}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>
                  Estado
                </InputLabel>

                <Select
                  label="Estado"
                  value={
                    form.status
                  }
                  onChange={(
                    event,
                  ) =>
                    setForm(
                      (current) => ({
                        ...current,
                        status:
                          event.target
                            .value,
                      }),
                    )
                  }
                >
                  {STATUSES.map(
                    ([
                      code,
                      label,
                    ]) => (
                      <MenuItem
                        key={code}
                        value={code}
                      >
                        {label}
                      </MenuItem>
                    ),
                  )}
                </Select>
              </FormControl>
            </Stack>

            <Stack
              direction={{
                xs: "column",
                sm: "row",
              }}
              sx={{ gap: 2 }}
            >
              <TextField
                fullWidth
                type="datetime-local"
                label="Inicio"
                value={localInput(
                  form.start,
                )}
                onChange={(
                  event,
                ) =>
                  setForm(
                    (current) => ({
                      ...current,
                      start:
                        new Date(
                          event.target
                            .value,
                        ).toISOString(),
                    }),
                  )
                }
                slotProps={{
                  inputLabel: {
                    shrink: true,
                  },
                }}
              />

              <TextField
                fullWidth
                type="datetime-local"
                label="Término"
                value={localInput(
                  form.end,
                )}
                onChange={(
                  event,
                ) =>
                  setForm(
                    (current) => ({
                      ...current,
                      end:
                        new Date(
                          event.target
                            .value,
                        ).toISOString(),
                    }),
                  )
                }
                slotProps={{
                  inputLabel: {
                    shrink: true,
                  },
                }}
              />

              <TextField
                type="number"
                label="Horas estimadas"
                value={
                  form.estimatedHours
                }
                onChange={(
                  event,
                ) =>
                  setForm(
                    (current) => ({
                      ...current,
                      estimatedHours:
                        event.target
                          .value,
                    }),
                  )
                }
                slotProps={{
                  htmlInput: {
                    min: 0.5,
                    step: 0.5,
                  },
                }}
                sx={{
                  width: {
                    xs: "100%",
                    sm: 170,
                  },
                }}
              />
            </Stack>

            <Stack
              direction={{
                xs: "column",
                md: "row",
              }}
              sx={{ gap: 2 }}
            >
              <TextField
                fullWidth
                label="Cliente"
                value={form.client}
                onChange={(
                  event,
                ) =>
                  setForm(
                    (current) => ({
                      ...current,
                      client:
                        event.target
                          .value,
                    }),
                  )
                }
              />

              <TextField
                fullWidth
                label="Vehículo o patente"
                value={
                  form.vehicle
                }
                onChange={(
                  event,
                ) =>
                  setForm(
                    (current) => ({
                      ...current,
                      vehicle:
                        event.target
                          .value,
                    }),
                  )
                }
              />
            </Stack>

            <Divider />

            <Typography
              sx={{ fontWeight: 800 }}
            >
              Asignación de recursos
            </Typography>

            <Stack
              direction={{
                xs: "column",
                md: "row",
              }}
              sx={{ gap: 2 }}
            >
              <FormControl fullWidth>
                <InputLabel>
                  Mecánico
                </InputLabel>

                <Select
                  label="Mecánico"
                  value={
                    form.mechanicId
                  }
                  onChange={(
                    event,
                  ) =>
                    setForm(
                      (current) => ({
                        ...current,
                        mechanicId:
                          event.target
                            .value,
                      }),
                    )
                  }
                >
                  <MenuItem value="">
                    Sin asignar
                  </MenuItem>

                  {mechanics.map(
                    (item) => (
                      <MenuItem
                        key={item.id}
                        value={item.id}
                      >
                        {item.name}
                      </MenuItem>
                    ),
                  )}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>
                  Bahía
                </InputLabel>

                <Select
                  label="Bahía"
                  value={form.bayId}
                  onChange={(
                    event,
                  ) =>
                    setForm(
                      (current) => ({
                        ...current,
                        bayId:
                          event.target
                            .value,
                      }),
                    )
                  }
                >
                  <MenuItem value="">
                    Sin asignar
                  </MenuItem>

                  {resources.bays
                    .filter(
                      (item) =>
                        item.active,
                    )
                    .map((item) => (
                      <MenuItem
                        key={item.id}
                        value={item.id}
                      >
                        {item.name}
                      </MenuItem>
                    ))}
                </Select>
              </FormControl>

              <FormControl fullWidth>
                <InputLabel>
                  Elevador
                </InputLabel>

                <Select
                  label="Elevador"
                  value={
                    form.liftId
                  }
                  onChange={(
                    event,
                  ) =>
                    setForm(
                      (current) => ({
                        ...current,
                        liftId:
                          event.target
                            .value,
                      }),
                    )
                  }
                >
                  <MenuItem value="">
                    Sin asignar
                  </MenuItem>

                  {resources.lifts
                    .filter(
                      (item) =>
                        item.active,
                    )
                    .map((item) => (
                      <MenuItem
                        key={item.id}
                        value={item.id}
                      >
                        {item.name}
                      </MenuItem>
                    ))}
                </Select>
              </FormControl>
            </Stack>

            <TextField
              label="Responsable o asesor"
              value={
                form.responsible
              }
              onChange={(event) =>
                setForm(
                  (current) => ({
                    ...current,
                    responsible:
                      event.target
                        .value,
                  }),
                )
              }
            />

            <TextField
              multiline
              minRows={3}
              label="Notas"
              value={form.notes}
              onChange={(event) =>
                setForm(
                  (current) => ({
                    ...current,
                    notes:
                      event.target
                        .value,
                  }),
                )
              }
            />
          </Stack>
        </DialogContent>

        <DialogActions>
          {editing && (
            <Button
              color="error"
              onClick={remove}
              sx={{ mr: "auto" }}
            >
              Eliminar
            </Button>
          )}

          <Button
            onClick={() =>
              setDialogOpen(false)
            }
          >
            Cancelar
          </Button>

          <Button
            variant="contained"
            startIcon={<SaveIcon />}
            onClick={save}
          >
            Guardar actividad
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog
        open={resourcesOpen}
        onClose={() =>
          setResourcesOpen(false)
        }
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          Configuración de recursos
        </DialogTitle>

        <DialogContent>
          <Stack
            sx={{
              gap: 3,
              pt: 1,
            }}
          >
            {[
              [
                "mechanics",
                "Mecánicos",
              ],
              ["bays", "Bahías"],
              [
                "lifts",
                "Elevadores",
              ],
            ].map(
              ([
                resourceType,
                label,
              ]) => (
                <Box
                  key={
                    resourceType
                  }
                >
                  <Stack
                    direction="row"
                    sx={{
                      alignItems:
                        "center",
                      justifyContent:
                        "space-between",
                      gap: 1,
                      mb: 1,
                    }}
                  >
                    <Typography
                      variant="h6"
                    >
                      {label}
                    </Typography>

                    <Button
                      size="small"
                      startIcon={
                        <AddIcon />
                      }
                      onClick={() =>
                        addResource(
                          resourceType,
                        )
                      }
                    >
                      Agregar
                    </Button>
                  </Stack>

                  <Stack
                    direction="row"
                    sx={{
                      gap: 1,
                      flexWrap: "wrap",
                    }}
                  >
                    {resources[
                      resourceType
                    ].map((item) => (
                      <Chip
                        key={item.id}
                        label={
                          item.name
                        }
                        color={
                          item.active
                            ? "primary"
                            : "default"
                        }
                        variant={
                          item.active
                            ? "filled"
                            : "outlined"
                        }
                        onClick={() =>
                          toggleResource(
                            resourceType,
                            item.id,
                          )
                        }
                      />
                    ))}
                  </Stack>
                </Box>
              ),
            )}

            <Divider />

            <Typography variant="h6">
              Capacidad
            </Typography>

            <Stack
              direction={{
                xs: "column",
                sm: "row",
              }}
              sx={{ gap: 2 }}
            >
              <TextField
                type="number"
                label="Inicio jornada"
                value={
                  settings.workdayStart
                }
                onChange={(
                  event,
                ) =>
                  setSettings(
                    (current) => ({
                      ...current,
                      workdayStart:
                        Number(
                          event.target
                            .value,
                        ),
                    }),
                  )
                }
                slotProps={{
                  htmlInput: {
                    min: 0,
                    max: 23,
                  },
                }}
              />

              <TextField
                type="number"
                label="Fin jornada"
                value={
                  settings.workdayEnd
                }
                onChange={(
                  event,
                ) =>
                  setSettings(
                    (current) => ({
                      ...current,
                      workdayEnd:
                        Number(
                          event.target
                            .value,
                        ),
                    }),
                  )
                }
                slotProps={{
                  htmlInput: {
                    min: 1,
                    max: 24,
                  },
                }}
              />

              <TextField
                type="number"
                label="Horas por mecánico"
                value={
                  settings.capacityHoursPerMechanic
                }
                onChange={(
                  event,
                ) =>
                  setSettings(
                    (current) => ({
                      ...current,
                      capacityHoursPerMechanic:
                        Number(
                          event.target
                            .value,
                        ),
                    }),
                  )
                }
                slotProps={{
                  htmlInput: {
                    min: 1,
                    max: 24,
                  },
                }}
              />
            </Stack>
          </Stack>
        </DialogContent>

        <DialogActions>
          <Button
            variant="contained"
            onClick={() =>
              setResourcesOpen(false)
            }
          >
            Guardar y cerrar
          </Button>
        </DialogActions>
      </Dialog>

      <Snackbar
        open={notice.open}
        autoHideDuration={4200}
        onClose={() =>
          setNotice(
            (current) => ({
              ...current,
              open: false,
            }),
          )
        }
      >
        <Alert
          severity="success"
          variant="filled"
        >
          {notice.message}
        </Alert>
      </Snackbar>
    </Box>
  );
}
