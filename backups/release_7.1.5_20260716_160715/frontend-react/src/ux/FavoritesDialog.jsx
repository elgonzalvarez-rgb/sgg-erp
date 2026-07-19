import {
  Button,
  Checkbox,
  Dialog,
  DialogActions,
  DialogContent,
  DialogTitle,
  FormControlLabel,
  Stack,
  Typography,
} from "@mui/material";
import RestartAltIcon from "@mui/icons-material/RestartAlt";

import { useUX } from "./UXContext";


export default function FavoritesDialog({
  open,
  onClose,
}) {
  const {
    availableModules,
    favoriteIds,
    toggleFavorite,
    resetExperience,
  } = useUX();

  const groups =
    availableModules.reduce(
      (result, module) => {
        result[module.group] ||= [];
        result[module.group].push(
          module,
        );
        return result;
      },
      {},
    );

  function reset() {
    resetExperience();
  }

  return (
    <Dialog
      open={open}
      onClose={onClose}
      fullWidth
      maxWidth="md"
    >
      <DialogTitle>
        Personalizar accesos favoritos
      </DialogTitle>

      <DialogContent>
        <Typography
          color="text.secondary"
          sx={{ mb: 2 }}
        >
          Elige los módulos que quieres
          tener siempre visibles en tu
          espacio de trabajo.
        </Typography>

        <Stack gap={2.25}>
          {Object.entries(groups).map(
            ([group, modules]) => (
              <Stack
                key={group}
                gap={0.5}
              >
                <Typography
                  variant="overline"
                  color="primary.light"
                  sx={{
                    fontWeight: 850,
                    letterSpacing:
                      "0.09em",
                  }}
                >
                  {group}
                </Typography>

                <Stack
                  direction={{
                    xs: "column",
                    sm: "row",
                  }}
                  flexWrap="wrap"
                  gap={0.25}
                >
                  {modules.map(
                    (module) => (
                      <FormControlLabel
                        key={
                          module.id
                        }
                        control={
                          <Checkbox
                            checked={favoriteIds.includes(
                              module.id,
                            )}
                            onChange={() =>
                              toggleFavorite(
                                module.id,
                              )
                            }
                          />
                        }
                        label={
                          module.title
                        }
                        sx={{
                          minWidth: {
                            sm: "46%",
                            md: "31%",
                          },
                        }}
                      />
                    ),
                  )}
                </Stack>
              </Stack>
            ),
          )}
        </Stack>
      </DialogContent>

      <DialogActions>
        <Button
          startIcon={
            <RestartAltIcon />
          }
          onClick={reset}
        >
          Restaurar predeterminados
        </Button>

        <Button
          variant="contained"
          onClick={onClose}
        >
          Guardar y cerrar
        </Button>
      </DialogActions>
    </Dialog>
  );
}
