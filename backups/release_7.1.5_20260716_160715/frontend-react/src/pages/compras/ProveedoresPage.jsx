import { useCallback, useEffect, useState } from "react";
import {
  Alert,
  Box,
  Button,
  Card,
  CardContent,
  Chip,
  CircularProgress,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  IconButton,
  Stack,
  Table,
  TableBody,
  TableCell,
  TableContainer,
  TableHead,
  TableRow,
  TextField,
  Tooltip,
  Typography,
} from "@mui/material";
import AddBusinessIcon from "@mui/icons-material/AddBusiness";
import DeleteIcon from "@mui/icons-material/Delete";
import EditIcon from "@mui/icons-material/Edit";
import RefreshIcon from "@mui/icons-material/Refresh";

import {
  actualizarProveedor,
  crearProveedor,
  desactivarProveedor,
  listarProveedores,
} from "../../services/purchasingApi";

import "../../styles/financeVisual.css";
const EMPTY = {
  rut: "",
  razon_social: "",
  nombre_fantasia: "",
  giro: "",
  contacto: "",
  telefono: "",
  email: "",
  sitio_web: "",
  direccion: "",
  comuna: "",
  ciudad: "",
  region: "",
  condicion_pago: "",
  dias_credito: 0,
  plazo_entrega_dias: 0,
  banco: "",
  tipo_cuenta: "",
  numero_cuenta: "",
  observaciones: "",
  activo: true,
};

function errorMessage(error) {
  return (
    error?.response?.data?.error?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    "No fue posible completar la operación."
  );
}

export default function ProveedoresPage() {
  const [items, setItems] = useState([]);
  const [query, setQuery] = useState("");
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [dialogOpen, setDialogOpen] = useState(false);
  const [editing, setEditing] = useState(null);
  const [form, setForm] = useState(EMPTY);
  const [notice, setNotice] = useState(null);

  const load = useCallback(async () => {
    setLoading(true);
    try {
      const data = await listarProveedores({
        query: query || undefined,
      });
      setItems(Array.isArray(data) ? data : []);
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setLoading(false);
    }
  }, [query]);

  useEffect(() => {
    load();
  }, [load]);

  function openNew() {
    setEditing(null);
    setForm(EMPTY);
    setDialogOpen(true);
  }

  function openEdit(item) {
    setEditing(item);
    setForm({
      ...EMPTY,
      ...item,
    });
    setDialogOpen(true);
  }

  async function save() {
    if (!form.rut.trim() || !form.razon_social.trim()) {
      setNotice({
        severity: "warning",
        message: "RUT y razón social son obligatorios.",
      });
      return;
    }

    setSaving(true);
    try {
      const payload = {
        ...form,
        dias_credito: Number(form.dias_credito || 0),
        plazo_entrega_dias: Number(
          form.plazo_entrega_dias || 0,
        ),
      };

      if (editing) {
        await actualizarProveedor(editing.id, payload);
      } else {
        await crearProveedor(payload);
      }

      setDialogOpen(false);
      setNotice({
        severity: "success",
        message: editing
          ? "Proveedor actualizado."
          : "Proveedor creado.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    } finally {
      setSaving(false);
    }
  }

  async function deactivate(item) {
    if (
      !window.confirm(
        `¿Desactivar al proveedor ${item.razon_social}?`,
      )
    ) {
      return;
    }

    try {
      await desactivarProveedor(item.id);
      setNotice({
        severity: "success",
        message: "Proveedor desactivado.",
      });
      await load();
    } catch (error) {
      setNotice({
        severity: "error",
        message: errorMessage(error),
      });
    }
  }

  return (
    <Box className="sgg-finance-page">
      <Stack
        direction={{ xs: "column", md: "row" }}
        justifyContent="space-between"
        gap={2}
        sx={{ mb: 3 }}
      >
        <Box>
          <Typography variant="h4" sx={{ fontWeight: 700 }}>
            Proveedores
          </Typography>
          <Typography color="text.secondary">
            Gestión comercial y abastecimiento de repuestos.
          </Typography>
        </Box>

        <Button
          variant="contained"
          startIcon={<AddBusinessIcon />}
          onClick={openNew}
        >
          Nuevo proveedor
        </Button>
      </Stack>

      {notice && (
        <Alert
          severity={notice.severity}
          onClose={() => setNotice(null)}
          sx={{ mb: 2 }}
        >
          {notice.message}
        </Alert>
      )}

      <Card>
        <CardContent>
          <Stack
            direction={{ xs: "column", sm: "row" }}
            gap={1}
            sx={{ mb: 2 }}
          >
            <TextField
              fullWidth
              label="Buscar por RUT, razón social o contacto"
              value={query}
              onChange={(event) => setQuery(event.target.value)}
            />
            <Tooltip title="Actualizar">
              <IconButton onClick={load}>
                <RefreshIcon />
              </IconButton>
            </Tooltip>
          </Stack>

          {loading ? (
            <Stack
              sx={{
                minHeight: 220,
                alignItems: "center",
                justifyContent: "center",
              }}
            >
              <CircularProgress />
            </Stack>
          ) : (
            <TableContainer>
              <Table>
                <TableHead>
                  <TableRow>
                    <TableCell>RUT</TableCell>
                    <TableCell>Proveedor</TableCell>
                    <TableCell>Contacto</TableCell>
                    <TableCell>Condición</TableCell>
                    <TableCell>Entrega</TableCell>
                    <TableCell>Estado</TableCell>
                    <TableCell align="right">Acciones</TableCell>
                  </TableRow>
                </TableHead>
                <TableBody>
                  {items.map((item) => (
                    <TableRow key={item.id} hover>
                      <TableCell>{item.rut}</TableCell>
                      <TableCell>
                        <strong>{item.razon_social}</strong>
                        {item.nombre_fantasia && (
                          <Typography
                            variant="caption"
                            display="block"
                            color="text.secondary"
                          >
                            {item.nombre_fantasia}
                          </Typography>
                        )}
                      </TableCell>
                      <TableCell>
                        {item.contacto || "—"}
                        <Typography
                          variant="caption"
                          display="block"
                          color="text.secondary"
                        >
                          {item.email || item.telefono || ""}
                        </Typography>
                      </TableCell>
                      <TableCell>
                        {item.condicion_pago || "—"}
                      </TableCell>
                      <TableCell>
                        {item.plazo_entrega_dias || 0} día(s)
                      </TableCell>
                      <TableCell>
                        <Chip
                          size="small"
                          color={item.activo ? "success" : "default"}
                          label={item.activo ? "Activo" : "Inactivo"}
                        />
                      </TableCell>
                      <TableCell align="right">
                        <IconButton onClick={() => openEdit(item)}>
                          <EditIcon />
                        </IconButton>
                        <IconButton
                          color="error"
                          disabled={!item.activo}
                          onClick={() => deactivate(item)}
                        >
                          <DeleteIcon />
                        </IconButton>
                      </TableCell>
                    </TableRow>
                  ))}

                  {!items.length && (
                    <TableRow>
                      <TableCell colSpan={7}>
                        <Alert severity="info">
                          No existen proveedores registrados.
                        </Alert>
                      </TableCell>
                    </TableRow>
                  )}
                </TableBody>
              </Table>
            </TableContainer>
          )}
        </CardContent>
      </Card>

      <Dialog
        open={dialogOpen}
        onClose={() => !saving && setDialogOpen(false)}
        fullWidth
        maxWidth="md"
      >
        <DialogTitle>
          {editing ? "Editar proveedor" : "Nuevo proveedor"}
        </DialogTitle>

        <DialogContent>
          <Grid container spacing={2} sx={{ mt: 0 }}>
            {[
              ["rut", "RUT", 4],
              ["razon_social", "Razón social", 8],
              ["nombre_fantasia", "Nombre de fantasía", 6],
              ["giro", "Giro", 6],
              ["contacto", "Contacto", 4],
              ["telefono", "Teléfono", 4],
              ["email", "Correo", 4],
              ["sitio_web", "Sitio web", 6],
              ["condicion_pago", "Condición de pago", 6],
              ["direccion", "Dirección", 6],
              ["comuna", "Comuna", 3],
              ["ciudad", "Ciudad", 3],
              ["region", "Región", 4],
              ["banco", "Banco", 4],
              ["tipo_cuenta", "Tipo de cuenta", 4],
              ["numero_cuenta", "Número de cuenta", 4],
            ].map(([field, label, md]) => (
              <Grid size={{ xs: 12, md: md }} key={field}>
                <TextField
                  fullWidth
                  required={
                    field === "rut" ||
                    field === "razon_social"
                  }
                  label={label}
                  value={form[field] ?? ""}
                  onChange={(event) =>
                    setForm((current) => ({
                      ...current,
                      [field]: event.target.value,
                    }))
                  }
                />
              </Grid>
            ))}

            <Grid size={{ xs: 12, md: 6 }}>
              <TextField
                fullWidth
                type="number"
                label="Días de crédito"
                value={form.dias_credito}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    dias_credito: event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12, md: 6 }}>
              <TextField
                fullWidth
                type="number"
                label="Plazo de entrega (días)"
                value={form.plazo_entrega_dias}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    plazo_entrega_dias: event.target.value,
                  }))
                }
              />
            </Grid>

            <Grid size={{ xs: 12 }}>
              <TextField
                fullWidth
                multiline
                minRows={3}
                label="Observaciones"
                value={form.observaciones ?? ""}
                onChange={(event) =>
                  setForm((current) => ({
                    ...current,
                    observaciones: event.target.value,
                  }))
                }
              />
            </Grid>
          </Grid>
        </DialogContent>

        <DialogActions>
          <Button
            disabled={saving}
            onClick={() => setDialogOpen(false)}
          >
            Cancelar
          </Button>
          <Button
            variant="contained"
            disabled={saving}
            onClick={save}
          >
            {saving ? "Guardando..." : "Guardar"}
          </Button>
        </DialogActions>
      </Dialog>
    </Box>
  );
}
