import {
  Box,
  Button,
  Stack,
  Typography,
} from "@mui/material";
import HistoryIcon from "@mui/icons-material/History";
import {
  useNavigate,
} from "react-router-dom";

import {
  getModuleById,
} from "./moduleCatalog";


function relativeTime(value) {
  const date = new Date(value);
  const seconds = Math.max(
    1,
    Math.round(
      (Date.now() -
        date.getTime()) /
        1000,
    ),
  );

  if (seconds < 60) {
    return "hace unos segundos";
  }

  const minutes = Math.round(
    seconds / 60,
  );

  if (minutes < 60) {
    return `hace ${minutes} min`;
  }

  const hours = Math.round(
    minutes / 60,
  );

  if (hours < 24) {
    return `hace ${hours} h`;
  }

  return date.toLocaleDateString(
    "es-CL",
    {
      day: "2-digit",
      month: "short",
    },
  );
}


export default function ActivityTimeline({
  items,
  limit = 6,
}) {
  const navigate = useNavigate();
  const visible = items.slice(
    0,
    limit,
  );

  if (visible.length === 0) {
    return (
      <Stack
        sx={{
          py: 4,
          alignItems: "center",
          textAlign: "center",
        }}
      >
        <HistoryIcon
          color="disabled"
          sx={{ fontSize: 40 }}
        />

        <Typography
          sx={{
            mt: 1,
            fontWeight: 750,
          }}
        >
          Aún no hay actividad
        </Typography>

        <Typography
          variant="body2"
          color="text.secondary"
          sx={{ mt: 0.5 }}
        >
          Los módulos visitados aparecerán
          aquí automáticamente.
        </Typography>
      </Stack>
    );
  }

  return (
    <Stack>
      {visible.map(
        (item, index) => {
          const module =
            getModuleById(
              item.moduleId,
            );
          const Icon =
            module?.icon ||
            HistoryIcon;

          return (
            <Stack
              key={item.id}
              direction="row"
              gap={1.5}
              sx={{
                position:
                  "relative",
                pb:
                  index ===
                  visible.length - 1
                    ? 0
                    : 2,
              }}
            >
              <Stack
                sx={{
                  position:
                    "relative",
                  alignItems: "center",
                }}
              >
                <Box
                  sx={{
                    width: 36,
                    height: 36,
                    borderRadius: "50%",
                    display: "grid",
                    placeItems:
                      "center",
                    bgcolor:
                      "primary.main",
                    color:
                      "primary.contrastText",
                    zIndex: 1,
                  }}
                >
                  <Icon
                    sx={{
                      fontSize: 19,
                    }}
                  />
                </Box>

                {index !==
                  visible.length - 1 && (
                  <Box
                    sx={{
                      position:
                        "absolute",
                      top: 36,
                      bottom: -2,
                      width: 2,
                      bgcolor:
                        "divider",
                    }}
                  />
                )}
              </Stack>

              <Box
                sx={{
                  minWidth: 0,
                  flex: 1,
                  pt: 0.15,
                }}
              >
                <Button
                  variant="text"
                  size="small"
                  onClick={() =>
                    navigate(
                      item.pathname ||
                        module?.route ||
                        "/",
                    )
                  }
                  sx={{
                    justifyContent:
                      "flex-start",
                    p: 0,
                    minHeight: 0,
                    fontWeight: 750,
                    textAlign: "left",
                  }}
                >
                  {item.title}
                </Button>

                <Typography
                  variant="caption"
                  color="text.secondary"
                  sx={{
                    display: "block",
                    mt: 0.25,
                  }}
                >
                  {relativeTime(
                    item.occurredAt,
                  )}
                </Typography>
              </Box>
            </Stack>
          );
        },
      )}
    </Stack>
  );
}
