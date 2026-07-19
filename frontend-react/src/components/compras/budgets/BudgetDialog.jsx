import {
  Autocomplete,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  TextField,
} from "@mui/material";


export default function BudgetDialog({
  open,
  saving,
  suppliers,
  form,
  onClose,
  onChange,
  onSave,
}) {
  function update(field, value) {
    onChange({ [field]: value });
  }

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="md"
    >
      <DialogTitle>
        Nueva partida presupuestaria
      </DialogTitle>

      <DialogContent>
        <Grid
          container
          spacing={2}
          sx={{ mt: 0 }}
        >
          <Grid size={{ xs: 12, md: 6, }}>
            <TextField
              fullWidth
              required
              label="Nombre"
              value={form.nombre}
              onChange={(event) =>
                update(
                  "nombre",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 6, md: 3, }}>
            <TextField
              fullWidth
              required
              type="number"
              label="Año"
              value={form.anio}
              onChange={(event) =>
                update(
                  "anio",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 6, md: 3, }}>
            <TextField
              fullWidth
              required
              type="number"
              label="Mes"
              slotProps={{

                htmlInput: {

                  min: 1,

                  max: 12,
                },

              }}
              value={form.mes}
              onChange={(event) =>
                update(
                  "mes",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, }}>
            <Autocomplete
              options={suppliers}
              getOptionLabel={(supplier) =>
                `${supplier.razon_social} · ${supplier.rut}`
              }
              onChange={(_, supplier) =>
                update(
                  "proveedor_id",
                  supplier?.id || "",
                )
              }
              renderInput={(params) => (
                <TextField
                  {...params}
                  label="Proveedor específico (opcional)"
                  helperText={
                    "Sin proveedor, la ejecución considera todas las facturas del período."
                  }
                />
              )}
            />
          </Grid>

          <Grid size={{ xs: 12, md: 6, }}>
            <TextField
              fullWidth
              label="Centro de costo"
              value={form.centro_costo}
              onChange={(event) =>
                update(
                  "centro_costo",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 6, }}>
            <TextField
              fullWidth
              label="Categoría"
              value={form.categoria}
              onChange={(event) =>
                update(
                  "categoria",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 8, }}>
            <TextField
              fullWidth
              required
              type="number"
              label="Monto presupuestado"
              value={form.monto_presupuestado}
              onChange={(event) =>
                update(
                  "monto_presupuestado",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 4, }}>
            <TextField
              fullWidth
              required
              type="number"
              label="Alerta desde %"
              slotProps={{

                htmlInput: {

                  min: 1,

                  max: 100,
                },

              }}
              value={form.umbral_alerta}
              onChange={(event) =>
                update(
                  "umbral_alerta",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, }}>
            <TextField
              fullWidth
              multiline
              minRows={3}
              label="Observaciones"
              value={form.observaciones}
              onChange={(event) =>
                update(
                  "observaciones",
                  event.target.value,
                )
              }
            />
          </Grid>
        </Grid>
      </DialogContent>

      <DialogActions>
        <Button
          disabled={saving}
          onClick={onClose}
        >
          Cancelar
        </Button>

        <Button
          variant="contained"
          disabled={saving}
          onClick={onSave}
        >
          {saving
            ? "Guardando..."
            : "Crear presupuesto"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
