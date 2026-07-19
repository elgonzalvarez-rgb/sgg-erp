import {
  Autocomplete,
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControl,
  Grid,
  InputLabel,
  MenuItem,
  Select,
  TextField,
} from "@mui/material";
import ReceiptLongIcon from "@mui/icons-material/ReceiptLong";

import { money } from "./utils";


export default function InvoiceDialog({
  open,
  saving,
  form,
  suppliers,
  orders,
  onClose,
  onChange,
  onSave,
}) {
  const filteredOrders = form.proveedor_id
    ? orders.filter(
        (order) =>
          Number(order.proveedor_id) ===
          Number(form.proveedor_id),
      )
    : orders;

  function update(field, value) {
    const patch = { [field]: value };

    if (field === "neto") {
      patch.total =
        Number(value || 0) +
        Number(form.iva || 0);
    }

    if (field === "iva") {
      patch.total =
        Number(form.neto || 0) +
        Number(value || 0);
    }

    onChange(patch);
  }

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="md"
    >
      <DialogTitle>
        Nueva factura de proveedor
      </DialogTitle>

      <DialogContent>
        <Grid
          container
          spacing={2}
          sx={{ mt: 0 }}
        >
          <Grid size={{ xs: 12, md: 6, }}>
            <Autocomplete
              options={suppliers}
              getOptionLabel={(supplier) =>
                `${supplier.razon_social} · ${supplier.rut}`
              }
              onChange={(_, supplier) =>
                onChange({
                  proveedor_id:
                    supplier?.id || "",
                  orden_compra_id: "",
                })
              }
              renderInput={(params) => (
                <TextField
                  {...params}
                  required
                  label="Proveedor"
                />
              )}
            />
          </Grid>

          <Grid size={{ xs: 12, md: 3, }}>
            <TextField
              fullWidth
              required
              label="Folio"
              value={form.folio}
              onChange={(event) =>
                update(
                  "folio",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 3, }}>
            <FormControl fullWidth>
              <InputLabel>
                Documento
              </InputLabel>

              <Select
                label="Documento"
                value={form.tipo_documento}
                onChange={(event) =>
                  update(
                    "tipo_documento",
                    event.target.value,
                  )
                }
              >
                <MenuItem value="FACTURA">
                  Factura
                </MenuItem>
                <MenuItem value="FACTURA_EXENTA">
                  Factura exenta
                </MenuItem>
                <MenuItem value="NOTA_DEBITO">
                  Nota de débito
                </MenuItem>
              </Select>
            </FormControl>
          </Grid>

          <Grid size={{ xs: 12, }}>
            <Autocomplete
              options={filteredOrders}
              getOptionLabel={(order) =>
                `${order.numero} · ${money(
                  order.total,
                )}`
              }
              onChange={(_, order) =>
                update(
                  "orden_compra_id",
                  order?.id || "",
                )
              }
              renderInput={(params) => (
                <TextField
                  {...params}
                  label="Orden de compra asociada"
                />
              )}
            />
          </Grid>

          <Grid size={{ xs: 12, md: 6, }}>
            <TextField
              fullWidth
              required
              type="date"
              label="Fecha de emisión"
              InputLabelProps={{
                shrink: true,
              }}
              value={form.fecha_emision}
              onChange={(event) =>
                update(
                  "fecha_emision",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 6, }}>
            <TextField
              fullWidth
              required
              type="date"
              label="Fecha de vencimiento"
              InputLabelProps={{
                shrink: true,
              }}
              value={form.fecha_vencimiento}
              onChange={(event) =>
                update(
                  "fecha_vencimiento",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 4, }}>
            <TextField
              fullWidth
              type="number"
              label="Neto"
              value={form.neto}
              onChange={(event) =>
                update(
                  "neto",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 4, }}>
            <TextField
              fullWidth
              type="number"
              label="IVA"
              value={form.iva}
              onChange={(event) =>
                update(
                  "iva",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, md: 4, }}>
            <TextField
              fullWidth
              type="number"
              label="Total"
              value={form.total}
              onChange={(event) =>
                update(
                  "total",
                  event.target.value,
                )
              }
            />
          </Grid>

          <Grid size={{ xs: 12, }}>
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
          startIcon={<ReceiptLongIcon />}
          disabled={saving}
          onClick={onSave}
        >
          {saving
            ? "Guardando..."
            : "Registrar factura"}
        </Button>
      </DialogActions>
    </Dialog>
  );
}
