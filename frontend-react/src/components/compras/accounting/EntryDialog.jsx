import {
  Button,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  Grid,
  IconButton,
  MenuItem,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import AddIcon from "@mui/icons-material/Add";
import DeleteIcon from "@mui/icons-material/Delete";


export default function EntryDialog({
  open,
  saving,
  accounts,
  form,
  onClose,
  onChange,
  onSave,
}) {
  function updateLine(
    index,
    field,
    value,
  ) {
    const lines = form.lineas.map(
      (line, currentIndex) =>
        currentIndex === index
          ? {
              ...line,
              [field]: value,
            }
          : line,
    );

    onChange({ lineas: lines });
  }

  function addLine() {
    onChange({
      lineas: [
        ...form.lineas,
        {
          cuenta_id: "",
          descripcion: "",
          debe: 0,
          haber: 0,
          centro_costo: "",
        },
      ],
    });
  }

  function removeLine(index) {
    if (form.lineas.length <= 2) {
      return;
    }

    onChange({
      lineas: form.lineas.filter(
        (_, currentIndex) =>
          currentIndex !== index,
      ),
    });
  }

  return (
    <Dialog
      open={open}
      onClose={() => !saving && onClose()}
      fullWidth
      maxWidth="lg"
    >
      <DialogTitle>
        Nuevo asiento contable
      </DialogTitle>

      <DialogContent>
        <Stack sx={{ gap: 2, mt: 1 }}>
          <Grid container spacing={2}>
            <Grid size={{ xs: 12, md: 3, }}>
              <TextField
                fullWidth
                required
                type="date"
                label="Fecha"
                InputLabelProps={{
                  shrink: true,
                }}
                value={form.fecha}
                onChange={(event) =>
                  onChange({
                    fecha:
                      event.target.value,
                  })
                }
              />
            </Grid>

            <Grid size={{ xs: 12, md: 6, }}>
              <TextField
                fullWidth
                required
                label="Glosa"
                value={form.glosa}
                onChange={(event) =>
                  onChange({
                    glosa:
                      event.target.value,
                  })
                }
              />
            </Grid>

            <Grid size={{ xs: 12, md: 3, }}>
              <TextField
                fullWidth
                label="Referencia"
                value={form.referencia}
                onChange={(event) =>
                  onChange({
                    referencia:
                      event.target.value,
                  })
                }
              />
            </Grid>
          </Grid>

          <Typography variant="h6">
            Líneas del asiento
          </Typography>

          {form.lineas.map(
            (line, index) => (
              <Grid
                container
                spacing={1}
                key={index}
                alignItems="center"
              >
                <Grid size={{ xs: 12, md: 4, }}>
                  <TextField
                    fullWidth
                    select
                    label="Cuenta"
                    value={line.cuenta_id}
                    onChange={(event) =>
                      updateLine(
                        index,
                        "cuenta_id",
                        event.target.value,
                      )
                    }
                  >
                    {accounts.map(
                      (account) => (
                        <MenuItem
                          key={account.id}
                          value={account.id}
                        >
                          {account.codigo} ·{" "}
                          {account.nombre}
                        </MenuItem>
                      ),
                    )}
                  </TextField>
                </Grid>

                <Grid size={{ xs: 12, md: 3, }}>
                  <TextField
                    fullWidth
                    label="Descripción"
                    value={line.descripcion}
                    onChange={(event) =>
                      updateLine(
                        index,
                        "descripcion",
                        event.target.value,
                      )
                    }
                  />
                </Grid>

                <Grid size={{ xs: 5, md: 2, }}>
                  <TextField
                    fullWidth
                    type="number"
                    label="Debe"
                    value={line.debe}
                    onChange={(event) =>
                      updateLine(
                        index,
                        "debe",
                        event.target.value,
                      )
                    }
                  />
                </Grid>

                <Grid size={{ xs: 5, md: 2, }}>
                  <TextField
                    fullWidth
                    type="number"
                    label="Haber"
                    value={line.haber}
                    onChange={(event) =>
                      updateLine(
                        index,
                        "haber",
                        event.target.value,
                      )
                    }
                  />
                </Grid>

                <Grid size={{ xs: 2, md: 1, }}>
                  <IconButton
                    color="error"
                    onClick={() =>
                      removeLine(index)
                    }
                  >
                    <DeleteIcon />
                  </IconButton>
                </Grid>
              </Grid>
            ),
          )}

          <Button
            startIcon={<AddIcon />}
            onClick={addLine}
          >
            Agregar línea
          </Button>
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
          Crear asiento
        </Button>
      </DialogActions>
    </Dialog>
  );
}
