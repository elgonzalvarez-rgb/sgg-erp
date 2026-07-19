import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  InputLabel,
  MenuItem,
  Select,
  Stack,
  TextField,
} from "@mui/material";


export default function EntryDialog({
  open,
  saving,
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
      maxWidth="sm"
    >
      <DialogTitle>
        Agregar movimiento proyectado
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
          <TextField
            required
            type="date"
            label="Fecha"
            InputLabelProps={{
              shrink: true,
            }}
            value={form.fecha}
            onChange={(event) =>
              update(
                "fecha",
                event.target.value,
              )
            }
          />

          <FormControl fullWidth>
            <InputLabel>Tipo</InputLabel>

            <Select
              label="Tipo"
              value={form.tipo}
              onChange={(event) =>
                update(
                  "tipo",
                  event.target.value,
                )
              }
            >
              <MenuItem value="INGRESO">
                Ingreso
              </MenuItem>
              <MenuItem value="EGRESO">
                Egreso
              </MenuItem>
            </Select>
          </FormControl>

          <TextField
            required
            label="Descripción"
            value={form.descripcion}
            onChange={(event) =>
              update(
                "descripcion",
                event.target.value,
              )
            }
          />

          <TextField
            label="Categoría"
            value={form.categoria}
            onChange={(event) =>
              update(
                "categoria",
                event.target.value,
              )
            }
          />

          <TextField
            required
            type="number"
            label="Monto"
            value={form.monto}
            onChange={(event) =>
              update(
                "monto",
                event.target.value,
              )
            }
          />

          <TextField
            type="number"
            label="Probabilidad %"
            slotProps={{

              htmlInput: {

                min: 0,

                max: 100,
              },

            }}
            value={form.probabilidad}
            onChange={(event) =>
              update(
                "probabilidad",
                event.target.value,
              )
            }
          />

          <TextField
            label="Referencia"
            value={form.referencia}
            onChange={(event) =>
              update(
                "referencia",
                event.target.value,
              )
            }
          />
        </Stack>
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
            : "Agregar movimiento"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
