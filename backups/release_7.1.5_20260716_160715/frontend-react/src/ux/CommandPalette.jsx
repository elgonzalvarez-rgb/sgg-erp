import {
  useEffect,
  useMemo,
  useRef,
  useState,
} from "react";
import {
  Box,
  Chip,
  Dialog,
  DialogContent,
  InputAdornment,
  List,
  ListItemButton,
  ListItemIcon,
  ListItemText,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import SearchIcon from "@mui/icons-material/Search";
import StarIcon from "@mui/icons-material/Star";
import {
  useNavigate,
} from "react-router-dom";

import { useUX } from "./UXContext";


function normalize(value) {
  return String(value || "")
    .normalize("NFD")
    .replace(
      /[\u0300-\u036f]/g,
      "",
    )
    .toLowerCase();
}


export default function CommandPalette() {
  const navigate = useNavigate();
  const inputRef = useRef(null);
  const [query, setQuery] =
    useState("");

  const {
    availableModules,
    favoriteIds,
    commandPaletteOpen,
    openCommandPalette,
    closeCommandPalette,
  } = useUX();

  useEffect(() => {
    function handleKeyDown(event) {
      const command =
        event.ctrlKey ||
        event.metaKey;

      if (
        command &&
        event.key.toLowerCase() ===
          "k"
      ) {
        event.preventDefault();

        if (commandPaletteOpen) {
          closeCommandPalette();
        } else {
          openCommandPalette();
        }
      }

      if (
        event.key === "Escape" &&
        commandPaletteOpen
      ) {
        closeCommandPalette();
      }
    }

    window.addEventListener(
      "keydown",
      handleKeyDown,
    );

    return () =>
      window.removeEventListener(
        "keydown",
        handleKeyDown,
      );
  }, [
    closeCommandPalette,
    commandPaletteOpen,
    openCommandPalette,
  ]);

  useEffect(() => {
    if (!commandPaletteOpen) {
      setQuery("");
      return;
    }

    const timeout =
      window.setTimeout(() => {
        inputRef.current?.focus();
      }, 60);

    return () =>
      window.clearTimeout(timeout);
  }, [commandPaletteOpen]);

  const filtered = useMemo(() => {
    const term = normalize(query);

    const modules =
      term.length === 0
        ? availableModules
        : availableModules.filter(
            (module) =>
              normalize(
                [
                  module.title,
                  module.description,
                  module.group,
                  ...(module.keywords ||
                    []),
                ].join(" "),
              ).includes(term),
          );

    return [...modules].sort(
      (first, second) => {
        const firstFavorite =
          favoriteIds.includes(
            first.id,
          );
        const secondFavorite =
          favoriteIds.includes(
            second.id,
          );

        if (
          firstFavorite !==
          secondFavorite
        ) {
          return firstFavorite
            ? -1
            : 1;
        }

        return first.title.localeCompare(
          second.title,
          "es",
        );
      },
    );
  }, [
    availableModules,
    favoriteIds,
    query,
  ]);

  function goTo(module) {
    closeCommandPalette();
    navigate(module.route);
  }

  return (
    <Dialog
      open={commandPaletteOpen}
      onClose={closeCommandPalette}
      fullWidth
      maxWidth="sm"
      aria-labelledby="command-palette-title"
      slotProps={{
        paper: {
          sx: {
            position: "fixed",
            top: {
              xs: 16,
              sm: "9vh",
            },
            m: 0,
            maxHeight: {
              xs:
                "calc(100vh - 32px)",
              sm: "76vh",
            },
            overflow: "hidden",
          },
        },
      }}
    >
      <DialogContent
        sx={{ p: 0 }}
      >
        <Box
          sx={{
            p: 2,
            borderBottom: 1,
            borderColor: "divider",
          }}
        >
          <Typography
            id="command-palette-title"
            variant="overline"
            color="primary.light"
            sx={{
              display: "block",
              mb: 0.75,
              fontWeight: 850,
              letterSpacing: "0.1em",
            }}
          >
            Centro de comandos
          </Typography>

          <TextField
            inputRef={inputRef}
            fullWidth
            value={query}
            onChange={(event) =>
              setQuery(
                event.target.value,
              )
            }
            placeholder={
              "Buscar módulo o función..."
            }
            aria-label={
              "Buscar módulo o función"
            }
            slotProps={{
              input: {
                startAdornment: (
                  <InputAdornment position="start">
                    <SearchIcon />
                  </InputAdornment>
                ),
                endAdornment: (
                  <InputAdornment position="end">
                    <Chip
                      size="small"
                      variant="outlined"
                      label="Esc"
                    />
                  </InputAdornment>
                ),
              },
            }}
          />
        </Box>

        <List
          aria-label="Resultados del centro de comandos"
          sx={{
            py: 1,
            maxHeight: "58vh",
            overflowY: "auto",
          }}
        >
          {filtered.length === 0 && (
            <Box
              sx={{
                px: 3,
                py: 5,
                textAlign: "center",
              }}
            >
              <Typography
                sx={{ fontWeight: 750 }}
              >
                Sin resultados
              </Typography>

              <Typography
                variant="body2"
                color="text.secondary"
                sx={{ mt: 0.5 }}
              >
                Prueba con otro nombre,
                área o palabra clave.
              </Typography>
            </Box>
          )}

          {filtered.map((module) => {
            const Icon =
              module.icon;
            const favorite =
              favoriteIds.includes(
                module.id,
              );

            return (
              <ListItemButton
                key={module.id}
                onClick={() =>
                  goTo(module)
                }
                sx={{
                  mx: 1,
                  mb: 0.25,
                  borderRadius: 1.5,
                  alignItems:
                    "flex-start",
                }}
              >
                <ListItemIcon
                  sx={{
                    minWidth: 44,
                    mt: 0.4,
                    color:
                      "primary.light",
                  }}
                >
                  <Icon />
                </ListItemIcon>

                <ListItemText
                  primary={
                    <Stack
                      direction="row"
                      alignItems="center"
                      gap={0.75}
                    >
                      <Typography
                        component="span"
                        sx={{
                          fontWeight: 750,
                        }}
                      >
                        {module.title}
                      </Typography>

                      {favorite && (
                        <StarIcon
                          color="warning"
                          sx={{
                            fontSize: 16,
                          }}
                        />
                      )}
                    </Stack>
                  }
                  secondary={
                    <>
                      <Typography
                        component="span"
                        variant="body2"
                        color="text.secondary"
                      >
                        {
                          module.description
                        }
                      </Typography>

                      <Typography
                        component="span"
                        variant="caption"
                        color="text.disabled"
                        sx={{
                          display: "block",
                          mt: 0.35,
                        }}
                      >
                        {module.group}
                      </Typography>
                    </>
                  }
                />
              </ListItemButton>
            );
          })}
        </List>

        <Stack
          direction="row"
          justifyContent="space-between"
          alignItems="center"
          gap={1}
          sx={{
            px: 2,
            py: 1.25,
            borderTop: 1,
            borderColor: "divider",
            bgcolor:
              "background.default",
          }}
        >
          <Typography
            variant="caption"
            color="text.secondary"
          >
            Selecciona una opción para
            navegar
          </Typography>

          <Chip
            size="small"
            variant="outlined"
            label="Ctrl + K"
          />
        </Stack>
      </DialogContent>
    </Dialog>
  );
}
