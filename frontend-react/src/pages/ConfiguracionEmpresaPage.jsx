import { useEffect, useState } from "react";
import {
  Alert, Box, Button, Card, CardContent, CircularProgress, Divider,
  FormControlLabel, Grid, Snackbar, Switch, Tab, Tabs, TextField, Typography,
} from "@mui/material";
import SaveRoundedIcon from "@mui/icons-material/SaveRounded";
import BusinessRoundedIcon from "@mui/icons-material/BusinessRounded";
import StoreRoundedIcon from "@mui/icons-material/StoreRounded";
import {
  guardarConfiguracionEmpresa,
  listarSucursales,
  obtenerConfiguracionEmpresa,
} from "../services/configuracionService";

const initial = {
  razon_social: "", nombre_fantasia: "", rut: "", giro: "", direccion: "",
  comuna: "", ciudad: "", region: "", telefono: "", correo: "",
  sitio_web: "www.mantenimientosgg.cl", logo_url: "", color_primario: "#145DA0",
  moneda: "CLP", zona_horaria: "America/Santiago", tasa_iva: 19,
  folio_ot_prefijo: "OT", folio_recepcion_prefijo: "REC",
  permite_stock_negativo: false, exige_evidencia_cierre: true, activo: true,
};

export default function ConfiguracionEmpresaPage() {
  const [tab, setTab] = useState(0);
  const [form, setForm] = useState(initial);
  const [sucursales, setSucursales] = useState([]);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);
  const [error, setError] = useState("");
  const [ok, setOk] = useState(false);

  const load = async () => {
    setLoading(true);
    setError("");
    try {
      const [empresa, sedes] = await Promise.all([
        obtenerConfiguracionEmpresa(),
        listarSucursales(),
      ]);
      setForm({ ...initial, ...empresa });
      setSucursales(sedes);
    } catch (e) {
      setError(e?.response?.data?.detail || "No fue posible cargar la configuración.");
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => { load(); }, []);

  const change = (key) => (event) => {
    const value = event.target.type === "checkbox" ? event.target.checked : event.target.value;
    setForm((prev) => ({ ...prev, [key]: value }));
  };

  const save = async () => {
    setSaving(true);
    setError("");
    try {
      const saved = await guardarConfiguracionEmpresa({
        ...form,
        tasa_iva: Number(form.tasa_iva),
      });
      setForm({ ...initial, ...saved });
      document.documentElement.style.setProperty("--sgg-primary", saved.color_primario);
      setOk(true);
    } catch (e) {
      setError(e?.response?.data?.detail || "No fue posible guardar los cambios.");
    } finally {
      setSaving(false);
    }
  };

  if (loading) {
    return <Box sx={{ display: "grid", placeItems: "center", minHeight: 320 }}><CircularProgress /></Box>;
  }

  return (
    <Box sx={{ maxWidth: 1200, mx: "auto", pb: 5 }}>
      <Box sx={{ display: "flex", justifyContent: "space-between", gap: 2, mb: 3, flexWrap: "wrap" }}>
        <Box>
          <Typography variant="h4" fontWeight={700}>Configuración de la empresa</Typography>
          <Typography color="text.secondary">Identidad, parámetros operativos y sucursales de SGG.</Typography>
        </Box>
        <Button variant="contained" startIcon={<SaveRoundedIcon />} onClick={save} disabled={saving || tab !== 0}>
          {saving ? "Guardando..." : "Guardar · Control + S"}
        </Button>
      </Box>

      {error && <Alert severity="error" sx={{ mb: 2 }}>{error}</Alert>}

      <Card variant="outlined">
        <Tabs value={tab} onChange={(_, v) => setTab(v)} sx={{ px: 2 }}>
          <Tab icon={<BusinessRoundedIcon />} iconPosition="start" label="Empresa" />
          <Tab icon={<StoreRoundedIcon />} iconPosition="start" label={`Sucursales (${sucursales.length})`} />
        </Tabs>
        <Divider />
        <CardContent sx={{ p: { xs: 2, md: 3 } }}>
          {tab === 0 ? (
            <Grid container spacing={2.5}>
              {[
                ["razon_social", "Razón social"], ["nombre_fantasia", "Nombre de fantasía"],
                ["rut", "RUT"], ["giro", "Giro"], ["direccion", "Dirección"],
                ["comuna", "Comuna"], ["ciudad", "Ciudad"], ["region", "Región"],
                ["telefono", "Teléfono"], ["correo", "Correo"], ["sitio_web", "Sitio web"],
                ["moneda", "Moneda"], ["zona_horaria", "Zona horaria"],
                ["tasa_iva", "IVA (%)"], ["folio_ot_prefijo", "Prefijo OT"],
                ["folio_recepcion_prefijo", "Prefijo recepción"],
              ].map(([key, label]) => (
                <Grid item xs={12} md={key === "direccion" || key === "giro" ? 12 : 6} key={key}>
                  <TextField
                    fullWidth label={label} value={form[key] ?? ""}
                    type={key === "tasa_iva" ? "number" : "text"} onChange={change(key)}
                  />
                </Grid>
              ))}
              <Grid item xs={12} md={6}>
                <TextField fullWidth label="Color corporativo" value={form.color_primario} onChange={change("color_primario")} />
              </Grid>
              <Grid item xs={12} md={6}>
                <Box sx={{ height: 56, borderRadius: 2, bgcolor: form.color_primario, display: "grid", placeItems: "center", color: "#fff", fontWeight: 700 }}>
                  Vista previa del azul corporativo
                </Box>
              </Grid>
              <Grid item xs={12}>
                <FormControlLabel control={<Switch checked={form.exige_evidencia_cierre} onChange={change("exige_evidencia_cierre")} />} label="Exigir evidencia para cerrar una OT" />
                <FormControlLabel control={<Switch checked={form.permite_stock_negativo} onChange={change("permite_stock_negativo")} />} label="Permitir stock negativo" />
              </Grid>
            </Grid>
          ) : (
            <Grid container spacing={2}>
              {sucursales.map((s) => (
                <Grid item xs={12} md={6} key={s.id}>
                  <Card variant="outlined">
                    <CardContent>
                      <Typography fontWeight={700}>{s.nombre}</Typography>
                      <Typography variant="body2" color="text.secondary">{s.codigo}</Typography>
                      <Typography sx={{ mt: 1 }}>{[s.direccion, s.comuna, s.ciudad].filter(Boolean).join(", ") || "Sin dirección configurada"}</Typography>
                      <Typography variant="body2" sx={{ mt: 1 }}>{s.es_principal ? "Sucursal principal" : "Sucursal operativa"} · {s.activa ? "Activa" : "Inactiva"}</Typography>
                    </CardContent>
                  </Card>
                </Grid>
              ))}
            </Grid>
          )}
        </CardContent>
      </Card>
      <Snackbar open={ok} autoHideDuration={3000} onClose={() => setOk(false)} message="Configuración guardada correctamente" />
    </Box>
  );
}
