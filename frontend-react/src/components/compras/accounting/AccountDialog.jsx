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


export default function AccountDialog({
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
        Nueva cuenta contable
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
          <TextField
            required
            label="Código"
            value={form.codigo}
            onChange={(event) =>
              update(
                "codigo",
                event.target.value,
              )
            }
          />

          <TextField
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
              {[
                "ACTIVO",
                "PASIVO",
                "PATRIMONIO",
                "INGRESO",
                "GASTO",
                "ORDEN",
              ].map((value) => (
                <MenuItem
                  key={value}
                  value={value}
                >
                  {value}
                </MenuItem>
              ))}
            </Select>
          </FormControl>

          <FormControl fullWidth>
            <InputLabel>
              Naturaleza
            </InputLabel>
            <Select
              label="Naturaleza"
              value={form.naturaleza}
              onChange={(event) =>
                update(
                  "naturaleza",
                  event.target.value,
                )
              }
            >
              <MenuItem value="DEUDORA">
                Deudora
              </MenuItem>
              <MenuItem value="ACREEDORA">
                Acreedora
              </MenuItem>
            </Select>
          </FormControl>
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
          Crear cuenta
        </Button>
      </DialogActions>
    </Dialog>
  );
}
