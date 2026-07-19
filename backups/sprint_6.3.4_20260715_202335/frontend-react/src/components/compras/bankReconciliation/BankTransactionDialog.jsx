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


export default function BankTransactionDialog({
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
        Nuevo movimiento bancario
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
          <TextField
            required
            label="Banco"
            value={form.banco}
            onChange={(event) =>
              update("banco", event.target.value)
            }
          />

          <TextField
            required
            label="Cuenta"
            value={form.cuenta}
            onChange={(event) =>
              update("cuenta", event.target.value)
            }
          />

          <TextField
            required
            type="date"
            label="Fecha"
            InputLabelProps={{ shrink: true }}
            value={form.fecha}
            onChange={(event) =>
              update("fecha", event.target.value)
            }
          />

          <FormControl fullWidth>
            <InputLabel>Tipo</InputLabel>
            <Select
              label="Tipo"
              value={form.tipo}
              onChange={(event) =>
                update("tipo", event.target.value)
              }
            >
              <MenuItem value="EGRESO">
                Egreso
              </MenuItem>
              <MenuItem value="INGRESO">
                Ingreso
              </MenuItem>
            </Select>
          </FormControl>

          <TextField
            required
            type="number"
            label="Monto"
            value={form.monto}
            onChange={(event) =>
              update("monto", event.target.value)
            }
          />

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
            label="Referencia"
            value={form.referencia}
            onChange={(event) =>
              update(
                "referencia",
                event.target.value,
              )
            }
          />

          <TextField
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
            : "Registrar movimiento"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
