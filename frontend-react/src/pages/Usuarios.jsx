import { useCallback, useEffect, useMemo, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Paper,
  Select,
  Snackbar,
  Stack,
  Switch,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Typography,
} from "@mui/material";

import AddIcon from "@mui/icons-material/Add";
import EditIcon from "@mui/icons-material/Edit";
import LockResetIcon from "@mui/icons-material/LockReset";

import {
  actualizarUsuario,
  cambiarEstadoUsuario,
  crearUsuario,
  listarRoles,
  listarUsuarios,
  restablecerPassword,
} from "../api/usuariosApi";

import { useAuth } from "../context/AuthContext";
import TablePreferencesButton from "../components/common/TablePreferencesButton";

const EMPTY_FORM = {
  name: "",
  email: "",
  password: "",
  role_code: "TECNICO",
  active: true,
};

const EMPTY_NOTICE = {
  open: false,
  severity: "success",
  message: "",
};

/**
 * Convierte cualquier respuesta inesperada de la API en un texto seguro.
 * Evita errores como "Cannot convert object to primitive value".
 */
function safeText(value, fallback = "") {
  if (typeof value === "string") {
    return value;
  }

  if (typeof value === "number" || typeof value === "boolean") {
    return `${value}`;
  }

  if (value === null || value === undefined) {
    return fallback;
  }

  try {
    return JSON.stringify(value);
  } catch {
    return fallback;
  }
}

function getErrorMessage(
  error,
  fallback = "No fue posible completar la operación.",
) {
  const apiMessage = error?.response?.data?.error?.message;

  if (typeof apiMessage === "string" && apiMessage.trim()) {
    return apiMessage;
  }

  const detail = error?.response?.data?.detail;

  if (typeof detail === "string" && detail.trim()) {
    return detail;
  }

  if (Array.isArray(detail) && detail.length > 0) {
    const messages = detail
      .map((item) => item?.msg)
      .filter((message) => typeof message === "string");

    if (messages.length > 0) {
      return messages.join(" ");
    }
  }

  if (typeof error?.message === "string" && error.message.trim()) {
    return error.message;
  }

  return fallback;
}

/**
 * Algunas APIs devuelven directamente una lista y otras:
 * { items: [...] }, { data: [...] } o { results: [...] }.
 */
function normalizeList(value) {
  if (Array.isArray(value)) {
    return value;
  }

  if (Array.isArray(value?.items)) {
    return value.items;
  }

  if (Array.isArray(value?.data)) {
    return value.data;
  }

  if (Array.isArray(value?.results)) {
    return value.results;
  }

  return [];
}

function formatDate(value) {
  if (!value) {
    return "Sin ingreso";
  }

  const date = new Date(value);

  if (Number.isNaN(date.getTime())) {
    return "Sin ingreso";
  }

  return date.toLocaleString("es-CL");
}

export default function Usuarios() {
  const defaultColumns=[{id:"nombre",label:"Nombre",required:true},{id:"correo",label:"Correo"},{id:"rol",label:"Rol"},{id:"estado",label:"Estado"},{id:"ultimo",label:"Último acceso"},{id:"acciones",label:"Acciones",required:true}];
  const [tableColumns,setTableColumns]=useState(defaultColumns);
  const { hasPermission } = useAuth();

  const [usuarios, setUsuarios] = useState([]);
  const [roles, setRoles] = useState([]);
  const [loading, setLoading] = useState(true);

  const [q, setQ] = useState("");
  const [roleCode, setRoleCode] = useState("");
  const [activeFilter, setActiveFilter] = useState("");

  const [dialogOpen, setDialogOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY_FORM);
  const [saving, setSaving] = useState(false);

  const [resetTarget, setResetTarget] = useState(null);
  const [newPassword, setNewPassword] = useState("");
  const [resettingPassword, setResettingPassword] = useState(false);

  const [notice, setNotice] = useState(EMPTY_NOTICE);

  const canCreate = hasPermission("users.create");
  const canUpdate = hasPermission("users.update");
  const canDeactivate = hasPermission("users.deactivate");

  const params = useMemo(
    () => ({
      ...(q.trim() ? { q: q.trim() } : {}),
      ...(roleCode ? { role_code: roleCode } : {}),
      ...(activeFilter !== ""
        ? { active: activeFilter === "true" }
        : {}),
    }),
    [q, roleCode, activeFilter],
  );

  const showNotice = useCallback((severity, message) => {
    setNotice({
      open: true,
      severity,
      message: safeText(message, "Ocurrió un error inesperado."),
    });
  }, []);

  const load = useCallback(async () => {
    setLoading(true);

    try {
      const [usersResult, rolesResult] = await Promise.allSettled([
        listarUsuarios(params),
        listarRoles(),
      ]);

      if (usersResult.status === "fulfilled") {
        setUsuarios(normalizeList(usersResult.value));
      } else {
        setUsuarios([]);

        showNotice(
          "error",
          getErrorMessage(
            usersResult.reason,
            "No fue posible cargar los usuarios.",
          ),
        );
      }

      if (rolesResult.status === "fulfilled") {
        const rolesData = normalizeList(rolesResult.value);

        setRoles(
          rolesData.filter((role) => role?.active !== false),
        );
      } else {
        setRoles([]);

        showNotice(
          "error",
          getErrorMessage(
            rolesResult.reason,
            "No fue posible cargar los roles.",
          ),
        );
      }
    } catch (error) {
      setUsuarios([]);
      setRoles([]);

      showNotice(
        "error",
        getErrorMessage(
          error,
          "No fue posible cargar la administración de usuarios.",
        ),
      );
    } finally {
      setLoading(false);
    }
  }, [params, showNotice]);

  useEffect(() => {
    const timer = window.setTimeout(() => {
      load();
    }, 250);

    return () => window.clearTimeout(timer);
  }, [load]);

  function openCreate() {
    setEditing(null);

    setForm({
      ...EMPTY_FORM,
      role_code: roles.some((role) => role?.code === "TECNICO")
        ? "TECNICO"
        : roles[0]?.code || "",
    });

    setDialogOpen(true);
  }

  function openEdit(user) {
    setEditing(user);

    setForm({
      name: safeText(user?.name),
      email: safeText(user?.email),
      password: "",
      role_code:
        user?.role?.code ||
        roles[0]?.code ||
        "TECNICO",
      active: user?.active !== false,
    });

    setDialogOpen(true);
  }

  function closeUserDialog() {
    if (saving) {
      return;
    }

    setDialogOpen(false);
    setEditing(null);
    setForm(EMPTY_FORM);
  }

  async function saveUser() {
    const normalizedName = form.name.trim();
    const normalizedEmail = form.email.trim().toLowerCase();

    if (normalizedName.length < 2) {
      showNotice(
        "warning",
        "El nombre debe tener al menos 2 caracteres.",
      );
      return;
    }

    if (!normalizedEmail) {
      showNotice("warning", "Debes ingresar un correo.");
      return;
    }

    if (!form.role_code) {
      showNotice("warning", "Debes seleccionar un rol.");
      return;
    }

    if (!editing && form.password.length < 12) {
      showNotice(
        "warning",
        "La contraseña debe tener al menos 12 caracteres.",
      );
      return;
    }

    setSaving(true);

    try {
      const payload = {
        name: normalizedName,
        email: normalizedEmail,
        role_code: form.role_code,
        active: Boolean(form.active),
      };

      if (form.password) {
        payload.password = form.password;
      }

      if (editing) {
        await actualizarUsuario(editing.id, payload);
      } else {
        await crearUsuario({
          ...payload,
          password: form.password,
        });
      }

      closeUserDialog();

      showNotice(
        "success",
        editing
          ? "Usuario actualizado correctamente."
          : "Usuario creado correctamente.",
      );

      await load();
    } catch (error) {
      showNotice("error", getErrorMessage(error));
    } finally {
      setSaving(false);
    }
  }

  async function toggleStatus(user) {
    if (!canDeactivate) {
      showNotice(
        "error",
        "No tienes permisos para cambiar el estado del usuario.",
      );
      return;
    }

    try {
      await cambiarEstadoUsuario(
        user.id,
        !user.active,
      );

      showNotice(
        "success",
        user.active
          ? "Usuario desactivado correctamente."
          : "Usuario activado correctamente.",
      );

      await load();
    } catch (error) {
      showNotice("error", getErrorMessage(error));
    }
  }

  function openPasswordReset(user) {
    setResetTarget(user);
    setNewPassword("");
  }

  function closePasswordReset() {
    if (resettingPassword) {
      return;
    }

    setResetTarget(null);
    setNewPassword("");
  }

  async function confirmReset() {
    if (!resetTarget?.id) {
      showNotice(
        "error",
        "No fue posible identificar al usuario.",
      );
      return;
    }

    if (newPassword.length < 8) {
      showNotice(
        "warning",
        "La contraseña debe tener al menos 8 caracteres.",
      );
      return;
    }

    setResettingPassword(true);

    try {
      await restablecerPassword(
        resetTarget.id,
        newPassword,
      );

      closePasswordReset();

      showNotice(
        "success",
        "Contraseña restablecida correctamente.",
      );
    } catch (error) {
      showNotice("error", getErrorMessage(error));
    } finally {
      setResettingPassword(false);
    }
  }

  const formIsValid =
    form.name.trim().length >= 2 &&
    form.email.trim().length > 0 &&
    form.role_code &&
    (editing || form.password.length >= 12);

  const visibleColumns=tableColumns.filter(column=>column.visible!==false);
  function renderUserCell(id,user){
    if(id==="nombre") return safeText(user?.name,"Usuario sin nombre");
    if(id==="correo") return safeText(user?.email,"Sin correo");
    if(id==="rol") return <Chip label={safeText(user?.role?.name,"Sin rol")} size="small" variant={user?.role?"filled":"outlined"}/>;
    if(id==="estado") return <Stack direction="row" alignItems="center" gap={1}><Switch checked={Boolean(user?.active)} disabled={!canDeactivate} onChange={()=>toggleStatus(user)}/><Typography variant="body2">{user?.active?"Activo":"Inactivo"}</Typography></Stack>;
    if(id==="ultimo") return formatDate(user?.last_login);
    return <>{canUpdate&&<Button size="small" startIcon={<EditIcon/>} onClick={()=>openEdit(user)}>Editar</Button>}{canUpdate&&<Button size="small" startIcon={<LockResetIcon/>} onClick={()=>openPasswordReset(user)}>Clave</Button>}</>;
  }

  return (
    <Box>
      <Stack
        sx={{
          flexDirection: {
            xs: "column",
            md: "row",
          },
          justifyContent: "space-between",
          alignItems: {
            xs: "stretch",
            md: "center",
          },
          gap: 2,
          mb: 3,
        }}
      >
        <Box>
          <Typography variant="h4">
            Usuarios y accesos
          </Typography>

          <Typography color="text.secondary">
            Administra cuentas, roles, estado y credenciales.
          </Typography>
        </Box>

        <Stack direction={{xs:"column",sm:"row"}} gap={1}><TablePreferencesButton storageKey="sgg_table_usuarios_v1" columns={defaultColumns} onChange={setTableColumns}/>{canCreate && (
          <Button
            variant="contained"
            startIcon={<AddIcon />}
            onClick={openCreate}
          >
            Nuevo usuario
          </Button>
        )}</Stack>
      </Stack>

      <Paper sx={{ p: 2, mb: 2 }}>
        <Stack
          sx={{
            flexDirection: {
              xs: "column",
              md: "row",
            },
            gap: 2,
          }}
        >
          <TextField
            fullWidth
            label="Buscar por nombre o correo"
            value={q}
            onChange={(event) => setQ(event.target.value)}
          />

          <FormControl sx={{ minWidth: 200 }}>
            <InputLabel id="role-filter-label">
              Rol
            </InputLabel>

            <Select
              labelId="role-filter-label"
              value={roleCode}
              label="Rol"
              onChange={(event) =>
                setRoleCode(event.target.value)
              }
            >
              <MenuItem value="">Todos</MenuItem>

              {roles.map((role) => (
                <MenuItem
                  key={role.id ?? role.code}
                  value={role.code}
                >
                  {safeText(role.name, role.code)}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          <FormControl sx={{ minWidth: 180 }}>
            <InputLabel id="status-filter-label">
              Estado
            </InputLabel>

            <Select
              labelId="status-filter-label"
              value={activeFilter}
              label="Estado"
              onChange={(event) =>
                setActiveFilter(event.target.value)
              }
            >
              <MenuItem value="">Todos</MenuItem>
              <MenuItem value="true">Activos</MenuItem>
              <MenuItem value="false">Inactivos</MenuItem>
            </Select>
          </FormControl>
        </Stack>
      </Paper>

      <TableContainer component={Paper}>
        <Table>
          <TableHead>
            <TableRow>
              {visibleColumns.map(column=><TableCell key={column.id} align={column.id==="acciones"?"right":"left"}>{column.label}</TableCell>)}
            </TableRow>
          </TableHead>

          <TableBody>
            {loading && (
              <TableRow>
                <TableCell colSpan={visibleColumns.length}>
                  <Stack
                    sx={{
                      minHeight: 140,
                      alignItems: "center",
                      justifyContent: "center",
                      gap: 1.5,
                    }}
                  >
                    <CircularProgress size={32} />

                    <Typography color="text.secondary">
                      Cargando usuarios...
                    </Typography>
                  </Stack>
                </TableCell>
              </TableRow>
            )}

            {!loading && usuarios.length === 0 && (
              <TableRow>
                <TableCell colSpan={visibleColumns.length}>
                  <Alert severity="info">
                    No hay usuarios para los filtros
                    seleccionados.
                  </Alert>
                </TableCell>
              </TableRow>
            )}

            {!loading &&
              usuarios.map((user) => (
                <TableRow key={user.id} hover>
                  {visibleColumns.map(column=><TableCell key={column.id} align={column.id==="acciones"?"right":"left"}>{renderUserCell(column.id,user)}</TableCell>)}
                  {/* <TableCell>
                    {safeText(
                      user?.name,
                      "Usuario sin nombre",
                    )}
                  </TableCell>

                  <TableCell>
                    {safeText(user?.email, "Sin correo")}
                  </TableCell>

                  <TableCell>
                    <Chip
                      label={safeText(
                        user?.role?.name,
                        "Sin rol",
                      )}
                      size="small"
                      variant={
                        user?.role
                          ? "filled"
                          : "outlined"
                      }
                    />
                  </TableCell>

                  <TableCell>
                    <Stack
                      sx={{
                        flexDirection: "row",
                        alignItems: "center",
                        gap: 1,
                      }}
                    >
                      <Switch
                        checked={Boolean(user?.active)}
                        disabled={!canDeactivate}
                        onChange={() =>
                          toggleStatus(user)
                        }
                        slotProps={{
                          input: {
                            "aria-label": `Cambiar estado de ${safeText(
                              user?.name,
                              "usuario",
                            )}`,
                          },
                        }}
                      />

                      <Typography variant="body2">
                        {user?.active
                          ? "Activo"
                          : "Inactivo"}
                      </Typography>
                    </Stack>
                  </TableCell>

                  <TableCell>
                    {formatDate(user?.last_login)}
                  </TableCell>

                  <TableCell align="right">
                    {canUpdate && (
                      <Button
                        size="small"
                        startIcon={<EditIcon />}
                        onClick={() => openEdit(user)}
                      >
                        Editar
                      </Button>
                    )}

                    {canUpdate && (
                      <Button
                        size="small"
                        startIcon={<LockResetIcon />}
                        onClick={() =>
                          openPasswordReset(user)
                        }
                      >
                        Clave
                      </Button>
                    )}
                  </TableCell> */}
                </TableRow>
              ))}
          </TableBody>
        </Table>
      </TableContainer>

      <Dialog
        open={dialogOpen}
        onClose={closeUserDialog}
        fullWidth
        maxWidth="sm"
      >
        <DialogTitle>
          {editing
            ? "Editar usuario"
            : "Crear usuario"}
        </DialogTitle>

        <DialogContent>
          <Stack sx={{ gap: 2, mt: 1 }}>
            <TextField
              label="Nombre"
              value={form.name}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  name: event.target.value,
                }))
              }
              required
              autoFocus
            />

            <TextField
              label="Correo"
              type="email"
              value={form.email}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  email: event.target.value,
                }))
              }
              required
            />

            <TextField
              label={
                editing
                  ? "Nueva contraseña (opcional)"
                  : "Contraseña"
              }
              type="password"
              value={form.password}
              onChange={(event) =>
                setForm((current) => ({
                  ...current,
                  password: event.target.value,
                }))
              }
              required={!editing}
              helperText="Mínimo 8 caracteres"
            />

            <FormControl required>
              <InputLabel id="user-role-label">
                Rol
              </InputLabel>

              <Select
                labelId="user-role-label"
                value={form.role_code}
                label="Rol"
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    role_code: event.target.value,
                  }))
                }
              >
                {roles.length === 0 && (
                  <MenuItem value="" disabled>
                    No hay roles disponibles
                  </MenuItem>
                )}

                {roles.map((role) => (
                  <MenuItem
                    key={role.id ?? role.code}
                    value={role.code}
                  >
                    {safeText(role.name, role.code)}
                  </MenuItem>
                ))}
              </Select>
            </FormControl>

            <Stack
              sx={{
                flexDirection: "row",
                alignItems: "center",
                gap: 1,
              }}
            >
              <Switch
                checked={Boolean(form.active)}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    active: event.target.checked,
                  }))
                }
              />

              <Typography>
                {form.active
                  ? "Usuario activo"
                  : "Usuario inactivo"}
              </Typography>
            </Stack>
          </Stack>
        </DialogContent>

        <DialogActions>
          <Button
            onClick={closeUserDialog}
            disabled={saving}
          >
            Cancelar
          </Button>

          <Button
            variant="contained"
            onClick={saveUser}
            disabled={!formIsValid || saving}
          >
            {saving ? "Guardando..." : "Guardar"}
          </Button>
        </DialogActions>
      </Dialog>

      <Dialog
        open={Boolean(resetTarget)}
        onClose={closePasswordReset}
        fullWidth
        maxWidth="xs"
      >
        <DialogTitle>
          Restablecer contraseña
        </DialogTitle>

        <DialogContent>
          <Typography
            variant="body2"
            color="text.secondary"
            sx={{ mt: 1, mb: 2 }}
          >
            Usuario:{" "}
            {safeText(
              resetTarget?.name,
              "Sin identificar",
            )}
          </Typography>

          <TextField
            fullWidth
            label="Nueva contraseña"
            type="password"
            value={newPassword}
            onChange={(event) =>
              setNewPassword(event.target.value)
            }
            helperText="Mínimo 8 caracteres"
            autoFocus
          />
        </DialogContent>

        <DialogActions>
          <Button
            onClick={closePasswordReset}
            disabled={resettingPassword}
          >
            Cancelar
          </Button>

          <Button
            variant="contained"
            onClick={confirmReset}
            disabled={
              newPassword.length < 8 ||
              resettingPassword
            }
          >
            {resettingPassword
              ? "Restableciendo..."
              : "Restablecer"}
          </Button>
        </DialogActions>
      </Dialog>

      <Snackbar
        open={notice.open}
        autoHideDuration={5000}
        onClose={() =>
          setNotice((current) => ({
            ...current,
            open: false,
          }))
        }
        anchorOrigin={{
          vertical: "bottom",
          horizontal: "left",
        }}
      >
        <Alert
          severity={notice.severity}
          variant="filled"
          onClose={() =>
            setNotice((current) => ({
              ...current,
              open: false,
            }))
          }
        >
          {safeText(
            notice.message,
            "Ocurrió un error inesperado.",
          )}
        </Alert>
      </Snackbar>
    </Box>
  );
}
