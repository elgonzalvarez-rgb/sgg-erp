import {
  Alert,
  Autocomplete,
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
import EventIcon from "@mui/icons-material/Event";

import { money } from "./utils";


export default function ScheduleDialog({
  open,
  saving,
  invoices,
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
        Programar pago
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
          <Autocomplete
            options={invoices}
            getOptionLabel={(invoice) =>
              `${invoice.folio} · ${
                invoice.proveedor
                  ?.razon_social || ""
              } · Saldo ${money(
                invoice.saldo,
              )}`
            }
            onChange={(_, invoice) =>
              onChange({
                factura_id:
                  invoice?.id || "",
                monto_programado:
                  invoice?.saldo || 0,
              })
            }
            renderInput={(params) => (
              <TextField
                {...params}
                required
                label="Factura"
              />
            )}
          />

          <TextField
            fullWidth
            required
            type="datetime-local"
            label="Fecha programada"
            InputLabelProps={{
              shrink: true,
            }}
            value={form.fecha_programada}
            onChange={(event) =>
              update(
                "fecha_programada",
                event.target.value,
              )
            }
          />

          <TextField
            fullWidth
            required
            type="number"
            label="Monto programado"
            value={form.monto_programado}
            onChange={(event) =>
              update(
                "monto_programado",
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
            label="Cuenta de destino"
            value={form.cuenta_destino}
            onChange={(event) =>
              update(
                "cuenta_destino",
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

          <Alert severity="info">
            El usuario que solicita el pago no
            podrá aprobarlo.
          </Alert>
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
          startIcon={<EventIcon />}
          disabled={saving}
          onClick={onSave}
        >
          {saving
            ? "Programando..."
            : "Solicitar aprobación"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
