import {
  Box,
  Card,
  CardActionArea,
  Chip,
  IconButton,
  Stack,
  Tooltip,
  Typography,
} from "@mui/material";
import StarIcon from "@mui/icons-material/Star";
import {
  alpha,
} from "@mui/material/styles";
import {
  useNavigate,
} from "react-router-dom";

import { useUX } from "./UXContext";


export default function FavoriteModuleCard({
  module,
}) {
  const navigate = useNavigate();
  const {
    toggleFavorite,
  } = useUX();
  const Icon = module.icon;

  return (
    <Card
      variant="outlined"
      sx={{
        height: "100%",
        boxShadow: "none",
        position: "relative",
        overflow: "hidden",
        "&::after": {
          content: '""',
          position: "absolute",
          width: 100,
          height: 100,
          right: -45,
          bottom: -50,
          borderRadius: "50%",
          bgcolor: (theme) =>
            alpha(
              theme.palette.primary
                .main,
              0.12,
            ),
          pointerEvents: "none",
        },
      }}
    >
      <CardActionArea
        onClick={() =>
          navigate(module.route)
        }
        aria-label={`Abrir ${module.title}`}
        sx={{
          height: "100%",
          p: 2,
          alignItems: "flex-start",
        }}
      >
        <Stack
          direction="row"
          gap={1.5}
         sx={{ alignItems: "flex-start", }}>
          <Box
            aria-hidden="true"
            sx={{
              width: 44,
              height: 44,
              borderRadius: 2,
              display: "grid",
              placeItems: "center",
              flexShrink: 0,
              bgcolor: "primary.main",
              color:
                "primary.contrastText",
            }}
          >
            <Icon />
          </Box>

          <Box
            sx={{
              flex: 1,
              minWidth: 0,
              pr: 2.5,
            }}
          >
            <Typography
              sx={{
                fontWeight: 800,
                lineHeight: 1.25,
              }}
            >
              {module.shortTitle ||
                module.title}
            </Typography>

            <Typography
              variant="body2"
              color="text.secondary"
              sx={{
                mt: 0.5,
                lineHeight: 1.45,
              }}
            >
              {module.description}
            </Typography>

            <Chip
              size="small"
              variant="outlined"
              label={module.group}
              sx={{ mt: 1.25 }}
            />
          </Box>
        </Stack>
      </CardActionArea>

      <Tooltip title="Quitar de favoritos">
        <IconButton
          aria-label={`Quitar ${module.title} de favoritos`}
          size="small"
          color="warning"
          onClick={(event) => {
            event.preventDefault();
            event.stopPropagation();
            toggleFavorite(
              module.id,
            );
          }}
          sx={{
            position: "absolute",
            top: 8,
            right: 8,
            zIndex: 2,
          }}
        >
          <StarIcon
            sx={{ fontSize: 19 }}
          />
        </IconButton>
      </Tooltip>
    </Card>
  );
}
