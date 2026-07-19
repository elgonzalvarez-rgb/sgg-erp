import { useEffect, useMemo, useState } from "react";
import {
  Alert, Box, Button, ButtonGroup, Card, CardContent, Chip, Dialog,
  DialogActions, DialogContent, DialogTitle, FormControl, IconButton,
  InputLabel, MenuItem, Select, Snackbar, Stack, TextField, Tooltip, Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import ChevronLeftIcon from "@mui/icons-material/ChevronLeft";
import ChevronRightIcon from "@mui/icons-material/ChevronRight";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import SaveIcon from "@mui/icons-material/Save";
import TodayIcon from "@mui/icons-material/Today";

import PageHeader from "../../components/common/PageHeader";
import { useAuth } from "../../context/AuthContext";
import { userDisplayName } from "../../utils/displayValue";
import { loadAgenda, newAgendaId, saveAgenda } from "../../features/agenda/agendaStorage";

const TYPES = [
  ["RECEPCION", "Recepción", "primary"],
  ["ENTREGA", "Entrega", "success"],
  ["MANTENCION", "Mantención", "warning"],
  ["RECORDATORIO", "Recordatorio", "info"],
  ["OT", "Orden de trabajo", "secondary"],
];

const WEEKDAYS = ["Lun", "Mar", "Mié", "Jue", "Vie", "Sáb", "Dom"];

function typeInfo(value) {
  const result = TYPES.find(([code]) => code === value) || TYPES[3];
  return { code: result[0], label: result[1], color: result[2] };
}

function dayStart(value) {
  const date = new Date(value);
  date.setHours(0, 0, 0, 0);
  return date;
}

function dateKey(value) {
  const date = new Date(value);
  return `${date.getFullYear()}-${String(date.getMonth() + 1).padStart(2, "0")}-${String(date.getDate()).padStart(2, "0")}`;
}

function addDays(value, amount) {
  const date = new Date(value);
  date.setDate(date.getDate() + amount);
  return date;
}

function addMonths(value, amount) {
  const date = new Date(value);
  date.setDate(1);
  date.setMonth(date.getMonth() + amount);
  return date;
}

function weekStart(value) {
  const date = dayStart(value);
  date.setDate(date.getDate() - ((date.getDay() + 6) % 7));
  return date;
}

function monthDays(value) {
  const first = new Date(value.getFullYear(), value.getMonth(), 1);
  const start = weekStart(first);
  return Array.from({ length: 42 }, (_, index) => addDays(start, index));
}

function weekDays(value) {
  const start = weekStart(value);
  return Array.from({ length: 7 }, (_, index) => addDays(start, index));
}

function localInput(value) {
  const date = new Date(value);
  return new Date(date.getTime() - date.getTimezoneOffset() * 60000).toISOString().slice(0, 16);
}

function time(value) {
  return new Date(value).toLocaleTimeString("es-CL", { hour: "2-digit", minute: "2-digit" });
}

function emptyEvent(initialDate) {
  const start = new Date(initialDate || Date.now());
  start.setHours(9, 0, 0, 0);
  const end = new Date(start);
  end.setHours(10, 0, 0, 0);
  return {
    title: "", type: "RECEPCION", start: start.toISOString(), end: end.toISOString(),
    client: "", vehicle: "", responsible: "", notes: "",
  };
}

function EventButton({ event, compact = false, onClick }) {
  const info = typeInfo(event.type);
  return (
    <Box
      component="button"
      type="button"
      onClick={() => onClick(event)}
      sx={{
        width: "100%", border: 0, p: compact ? 0.65 : 1, borderRadius: 1.4,
        bgcolor: `${info.color}.main`, color: `${info.color}.contrastText`,
        cursor: "pointer", textAlign: "left", font: "inherit",
        "&:hover": { filter: "brightness(1.08)" },
      }}
    >
      <Typography variant="caption" noWrap sx={{ display: "block", fontWeight: 850 }}>
        {time(event.start)} · {event.title}
      </Typography>
      {!compact && (event.vehicle || event.client) && (
        <Typography variant="caption" noWrap sx={{ display: "block", mt: 0.35, opacity: 0.86 }}>
          {event.vehicle || event.client}
        </Typography>
      )}
    </Box>
  );
}

export default function AgendaPage() {
  const { usuario } = useAuth();
  const identity = usuario?.id || usuario?.correo || usuario?.email || userDisplayName(usuario, "usuario");

  const [events, setEvents] = useState([]);
  const [cursor, setCursor] = useState(new Date());
  const [view, setView] = useState("month");
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(emptyEvent(new Date()));
  const [formError, setFormError] = useState("");
  const [notice, setNotice] = useState({ open: false, message: "" });

  useEffect(() => setEvents(loadAgenda(identity)), [identity]);
  useEffect(() => saveAgenda(identity, events), [identity, events]);

  const ordered = useMemo(
    () => [...events].sort((a, b) => new Date(a.start) - new Date(b.start)),
    [events],
  );

  const byDate = useMemo(
    () => ordered.reduce((result, event) => {
      const key = dateKey(event.start);
      result[key] ||= [];
      result[key].push(event);
      return result;
    }, {}),
    [ordered],
  );

  const selectedEvents = byDate[dateKey(cursor)] || [];
  const upcoming = ordered.filter((event) => new Date(event.end) >= new Date());

  function openNew(date) {
    setEditing(null);
    setForm(emptyEvent(date));
    setFormError("");
    setDialogOpen(true);
  }

  function openEdit(event) {
    setEditing(event);
    setForm({ ...event });
    setFormError("");
    setDialogOpen(true);
  }

  function save() {
    if (!form.title.trim()) {
      setFormError("Ingresa un título para la actividad.");
      return;
    }

    const start = new Date(form.start);
    const end = new Date(form.end);
    if (Number.isNaN(start.getTime()) || Number.isNaN(end.getTime()) || end <= start) {
      setFormError("El término debe ser posterior al inicio.");
      return;
    }

    if (editing) {
      setEvents((current) => current.map((event) => (
        event.id === editing.id
          ? { ...form, id: editing.id, start: start.toISOString(), end: end.toISOString(), updatedAt: new Date().toISOString() }
          : event
      )));
    } else {
      setEvents((current) => [...current, {
        ...form, id: newAgendaId(), start: start.toISOString(), end: end.toISOString(),
        createdAt: new Date().toISOString(), updatedAt: new Date().toISOString(),
      }]);
    }

    setDialogOpen(false);
    setNotice({ open: true, message: editing ? "Actividad actualizada." : "Actividad creada." });
  }

  function remove() {
    if (!editing || !window.confirm("¿Eliminar esta actividad?")) return;
    setEvents((current) => current.filter((event) => event.id !== editing.id));
    setDialogOpen(false);
    setNotice({ open: true, message: "Actividad eliminada." });
  }

  function move(amount) {
    if (view === "month") setCursor((current) => addMonths(current, amount));
    else if (view === "week") setCursor((current) => addDays(current, amount * 7));
    else setCursor((current) => addDays(current, amount));
  }

  const period = view === "month"
    ? cursor.toLocaleDateString("es-CL", { month: "long", year: "numeric" })
    : view === "week"
      ? `Semana del ${weekStart(cursor).toLocaleDateString("es-CL", { day: "2-digit", month: "short" })}`
      : cursor.toLocaleDateString("es-CL", { weekday: "long", day: "2-digit", month: "long", year: "numeric" });

  return (
    <Box sx={{ minWidth: 0 }}>
      <PageHeader
        eyebrow="Planificación operativa"
        title="Agenda inteligente del taller"
        subtitle="Organiza recepciones, entregas, mantenciones y recordatorios desde una vista central."
        actions={
          <Button variant="contained" startIcon={<AddIcon />} onClick={() => openNew(cursor)}>
            Nueva actividad
          </Button>
        }
      />

      <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", md: "repeat(3, minmax(0,1fr))" }, gap: 2, mb: 2.5 }}>
        {[
          ["Próximas actividades", upcoming.length, "Pendientes desde hoy", "primary"],
          ["Actividades del día", selectedEvents.length, dateKey(cursor), "info"],
          ["Recepciones próximas", upcoming.filter((event) => event.type === "RECEPCION").length, "Ingresos programados", "success"],
        ].map(([title, value, helper, color]) => (
          <Card key={title}>
            <CardContent>
              <Stack direction="row" sx={{ alignItems: "center", justifyContent: "space-between", gap: 1.5 }}>
                <Box>
                  <Typography variant="body2" color="text.secondary" sx={{ fontWeight: 700 }}>{title}</Typography>
                  <Typography variant="h4" sx={{ mt: 0.4, fontWeight: 900 }}>{value}</Typography>
                  <Typography variant="caption" color="text.secondary">{helper}</Typography>
                </Box>
                <Box sx={{ width: 46, height: 46, display: "grid", placeItems: "center", borderRadius: 2, bgcolor: `${color}.main`, color: `${color}.contrastText` }}>
                  <EventAvailableIcon />
                </Box>
              </Stack>
            </CardContent>
          </Card>
        ))}
      </Box>

      <Card>
        <CardContent>
          <Stack direction={{ xs: "column", lg: "row" }} sx={{ alignItems: { xs: "stretch", lg: "center" }, justifyContent: "space-between", gap: 2, mb: 2 }}>
            <Stack direction="row" sx={{ alignItems: "center", gap: 1, flexWrap: "wrap" }}>
              <Tooltip title="Anterior"><IconButton onClick={() => move(-1)}><ChevronLeftIcon /></IconButton></Tooltip>
              <Tooltip title="Siguiente"><IconButton onClick={() => move(1)}><ChevronRightIcon /></IconButton></Tooltip>
              <Button variant="outlined" startIcon={<TodayIcon />} onClick={() => setCursor(new Date())}>Hoy</Button>
              <Typography variant="h6" sx={{ ml: 1, textTransform: "capitalize" }}>{period}</Typography>
            </Stack>

            <ButtonGroup aria-label="Vista de agenda">
              {[["month", "Mes"], ["week", "Semana"], ["day", "Día"]].map(([value, label]) => (
                <Button key={value} variant={view === value ? "contained" : "outlined"} onClick={() => setView(value)}>
                  {label}
                </Button>
              ))}
            </ButtonGroup>
          </Stack>

          {view === "month" && (
            <Box sx={{ overflowX: "auto", border: 1, borderColor: "divider", borderRadius: 2 }}>
              <Box sx={{ minWidth: 900 }}>
                <Box sx={{ display: "grid", gridTemplateColumns: "repeat(7,minmax(0,1fr))", borderBottom: 1, borderColor: "divider" }}>
                  {WEEKDAYS.map((weekday) => (
                    <Typography key={weekday} variant="overline" sx={{ py: 1, textAlign: "center", fontWeight: 850 }} color="text.secondary">
                      {weekday}
                    </Typography>
                  ))}
                </Box>
                <Box sx={{ display: "grid", gridTemplateColumns: "repeat(7,minmax(0,1fr))" }}>
                  {monthDays(cursor).map((day) => {
                    const key = dateKey(day);
                    const dayEvents = byDate[key] || [];
                    const current = day.getMonth() === cursor.getMonth();
                    return (
                      <Box key={key} sx={{ minHeight: 132, p: 0.75, borderRight: 1, borderBottom: 1, borderColor: "divider", opacity: current ? 1 : 0.5 }}>
                        <Button onClick={() => openNew(day)} size="small" sx={{ minWidth: 32, fontWeight: 850 }}>{day.getDate()}</Button>
                        <Stack sx={{ gap: 0.45 }}>
                          {dayEvents.slice(0, 3).map((event) => (
                            <EventButton key={event.id} event={event} compact onClick={openEdit} />
                          ))}
                          {dayEvents.length > 3 && <Typography variant="caption" color="primary.light">+{dayEvents.length - 3} actividades</Typography>}
                        </Stack>
                      </Box>
                    );
                  })}
                </Box>
              </Box>
            </Box>
          )}

          {view === "week" && (
            <Box sx={{ display: "grid", gridTemplateColumns: { xs: "1fr", lg: "repeat(7,minmax(0,1fr))" }, gap: 1 }}>
              {weekDays(cursor).map((day) => {
                const dayEvents = byDate[dateKey(day)] || [];
                return (
                  <Box key={dateKey(day)} sx={{ minHeight: 320, p: 1.25, border: 1, borderColor: "divider", borderRadius: 2 }}>
                    <Stack direction="row" sx={{ alignItems: "center", justifyContent: "space-between", gap: 1, mb: 1 }}>
                      <Box>
                        <Typography sx={{ fontWeight: 850, textTransform: "capitalize" }}>
                          {day.toLocaleDateString("es-CL", { weekday: "short", day: "2-digit" })}
                        </Typography>
                        <Typography variant="caption" color="text.secondary">{dayEvents.length} actividad(es)</Typography>
                      </Box>
                      <IconButton size="small" onClick={() => openNew(day)}><AddIcon fontSize="small" /></IconButton>
                    </Stack>
                    <Stack sx={{ gap: 0.7 }}>
                      {dayEvents.map((event) => <EventButton key={event.id} event={event} onClick={openEdit} />)}
                      {!dayEvents.length && <Typography variant="body2" color="text.disabled" sx={{ py: 3, textAlign: "center" }}>Sin actividades</Typography>}
                    </Stack>
                  </Box>
                );
              })}
            </Box>
          )}

          {view === "day" && (
            <Stack sx={{ gap: 1.25 }}>
              {!selectedEvents.length && (
                <Alert severity="info">No hay actividades para este día. Usa “Nueva actividad” para planificar la jornada.</Alert>
              )}
              {selectedEvents.map((event) => {
                const info = typeInfo(event.type);
                return (
                  <Card key={event.id} variant="outlined">
                    <CardContent>
                      <Stack direction={{ xs: "column", md: "row" }} sx={{ alignItems: { xs: "stretch", md: "center" }, justifyContent: "space-between", gap: 2 }}>
                        <Box>
                          <Stack direction="row" sx={{ alignItems: "center", gap: 1, flexWrap: "wrap" }}>
                            <Typography variant="h6">{event.title}</Typography>
                            <Chip size="small" color={info.color} label={info.label} />
                          </Stack>
                          <Typography color="text.secondary" sx={{ mt: 0.35 }}>
                            {time(event.start)} – {time(event.end)}
                            {event.vehicle ? ` · ${event.vehicle}` : ""}
                            {event.client ? ` · ${event.client}` : ""}
                          </Typography>
                          {event.notes && <Typography variant="body2" color="text.secondary" sx={{ mt: 1 }}>{event.notes}</Typography>}
                        </Box>
                        <Button variant="outlined" onClick={() => openEdit(event)}>Editar</Button>
                      </Stack>
                    </CardContent>
                  </Card>
                );
              })}
            </Stack>
          )}

          <Stack direction="row" sx={{ gap: 1, flexWrap: "wrap", mt: 2 }}>
            {TYPES.map(([code, label, color]) => <Chip key={code} size="small" color={color} label={label} />)}
          </Stack>
        </CardContent>
      </Card>

      <Alert severity="info" sx={{ mt: 2 }}>
        Esta fase guarda la agenda localmente y de forma independiente para cada usuario. No modifica PostgreSQL.
      </Alert>

      <Dialog open={dialogOpen} onClose={() => setDialogOpen(false)} fullWidth maxWidth="sm">
        <DialogTitle>{editing ? "Editar actividad" : "Nueva actividad"}</DialogTitle>
        <DialogContent>
          <Stack sx={{ gap: 2, pt: 1 }}>
            <TextField
              autoFocus label="Título de la actividad" value={form.title}
              onChange={(event) => setForm((current) => ({ ...current, title: event.target.value }))}
              error={Boolean(formError)} helperText={formError || "Ej.: Recepción camión ABCD12"}
            />
            <FormControl fullWidth>
              <InputLabel>Tipo de actividad</InputLabel>
              <Select label="Tipo de actividad" value={form.type} onChange={(event) => setForm((current) => ({ ...current, type: event.target.value }))}>
                {TYPES.map(([code, label]) => <MenuItem key={code} value={code}>{label}</MenuItem>)}
              </Select>
            </FormControl>
            <Stack direction={{ xs: "column", sm: "row" }} sx={{ gap: 2 }}>
              <TextField
                fullWidth type="datetime-local" label="Inicio" value={localInput(form.start)}
                onChange={(event) => setForm((current) => ({ ...current, start: new Date(event.target.value).toISOString() }))}
                slotProps={{ inputLabel: { shrink: true } }}
              />
              <TextField
                fullWidth type="datetime-local" label="Término" value={localInput(form.end)}
                onChange={(event) => setForm((current) => ({ ...current, end: new Date(event.target.value).toISOString() }))}
                slotProps={{ inputLabel: { shrink: true } }}
              />
            </Stack>
            <Stack direction={{ xs: "column", sm: "row" }} sx={{ gap: 2 }}>
              <TextField fullWidth label="Cliente" value={form.client} onChange={(event) => setForm((current) => ({ ...current, client: event.target.value }))} />
              <TextField fullWidth label="Vehículo o patente" value={form.vehicle} onChange={(event) => setForm((current) => ({ ...current, vehicle: event.target.value }))} />
            </Stack>
            <TextField label="Responsable" value={form.responsible} onChange={(event) => setForm((current) => ({ ...current, responsible: event.target.value }))} />
            <TextField multiline minRows={3} label="Notas" value={form.notes} onChange={(event) => setForm((current) => ({ ...current, notes: event.target.value }))} />
          </Stack>
        </DialogContent>
        <DialogActions>
          {editing && <Button color="error" onClick={remove} sx={{ mr: "auto" }}>Eliminar</Button>}
          <Button onClick={() => setDialogOpen(false)}>Cancelar</Button>
          <Button variant="contained" startIcon={<SaveIcon />} onClick={save}>Guardar actividad</Button>
        </DialogActions>
      </Dialog>

      <Snackbar open={notice.open} autoHideDuration={4200} onClose={() => setNotice((current) => ({ ...current, open: false }))}>
        <Alert severity="success" variant="filled">{notice.message}</Alert>
      </Snackbar>
    </Box>
  );
}
