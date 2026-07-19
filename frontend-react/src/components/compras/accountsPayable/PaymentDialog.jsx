import {
  Alert,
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
import PaymentsIcon from "@mui/icons-material/Payments";

import { money } from "./utils";


export default function PaymentDialog({
  open,
  saving,
  invoice,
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
        Registrar pago
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
          <Alert severity="info">
            Saldo pendiente:{" "}
            {money(invoice?.saldo)}
          </Alert>

          <TextField
            fullWidth
            type="date"
            label="Fecha de pago"
            InputLabelProps={{
              shrink: true,
            }}
            value={form.fecha_pago}
            onChange={(event) =>
              update(
                "fecha_pago",
                event.target.value,
              )
            }
          />

          <TextField
            fullWidth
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

          <FormControl fullWidth>
            <InputLabel>
              Medio de pago
            </InputLabel>

            <Select
              label="Medio de pago"
              value={form.medio_pago}
              onChange={(event) =>
                update(
                  "medio_pago",
                  event.target.value,
                )
              }
            >
              <MenuItem value="TRANSFERENCIA">
                Transferencia
              </MenuItem>
              <MenuItem value="EFECTIVO">
                Efectivo
              </MenuItem>
              <MenuItem value="CHEQUE">
                Cheque
              </MenuItem>
              <MenuItem value="TARJETA">
                Tarjeta
              </MenuItem>
              <MenuItem value="OTRO">
                Otro
              </MenuItem>
            </Select>
          </FormControl>

          <TextField
            fullWidth
            label="Banco"
            value={form.banco}
            onChange={(event) =>
              update(
                "banco",
                event.target.value,
              )
            }
          />

          <TextField
            fullWidth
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
          startIcon={<PaymentsIcon />}
          disabled={saving}
          onClick={onSave}
        >
          {saving
            ? "Procesando..."
            : "Registrar pago"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
