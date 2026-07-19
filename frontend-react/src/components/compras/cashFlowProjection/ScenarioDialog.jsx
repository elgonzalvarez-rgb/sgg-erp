import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Stack,
  TextField,
} from "@mui/material";


export default function ScenarioDialog({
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
        Nuevo escenario
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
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

          <TextField
            type="number"
            label="Saldo inicial"
            value={form.saldo_inicial}
            onChange={(event) =>
              update(
                "saldo_inicial",
                event.target.value,
              )
            }
          />

          <TextField
            type="number"
            label="Horizonte en días"
            slotProps={{

              htmlInput: {

                min: 7,

                max: 365,
              },

            }}
            value={form.horizonte_dias}
            onChange={(event) =>
              update(
                "horizonte_dias",
                event.target.value,
              )
            }
          />

          <TextField
            multiline
            minRows={3}
            label="Descripción"
            value={form.descripcion}
            onChange={(event) =>
              update(
                "descripcion",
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
            : "Crear escenario"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
