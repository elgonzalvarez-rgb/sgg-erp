import {
  Card,
  CardContent,
  InputAdornment,
  Stack,
  TextField,
  Typography,
} from "@mui/material";
import BadgeIcon from "@mui/icons-material/Badge";
import PersonSearchIcon from "@mui/icons-material/PersonSearch";


export default function FiltroVehiculos({
  filters,
  onChange,
  total,
  visible,
}) {
  return (
    <Card sx={{ mb: 2.5 }}>
      <CardContent>
        <Stack
          direction={{
            xs: "column",
            md: "row",
          }}
          gap={2}
         sx={{ alignItems: {
            xs: "stretch",
            md: "center",
          }, }}>
          <Stack
            direction={{
              xs: "column",
              sm: "row",
            }}
            gap={2}
            sx={{ flex: 1 }}
          >
            <TextField
              fullWidth
              label="Buscar por Patente/Equipo"
              placeholder="Ej.: ABCD12"
              value={filters.patente}
              onChange={(event) =>
                onChange({
                  ...filters,
                  patente:
                    event.target.value,
                })
              }
              slotProps={{
                input: {
                  startAdornment: (
                    <InputAdornment position="start">
                      <BadgeIcon
                        fontSize="small"
                      />
                    </InputAdornment>
                  ),
                },
              }}
            />

            <TextField
              fullWidth
              label="Buscar por cliente o propietario"
              placeholder="Nombre o razón social"
              value={filters.cliente}
              onChange={(event) =>
                onChange({
                  ...filters,
                  cliente:
                    event.target.value,
                })
              }
              slotProps={{
                input: {
                  startAdornment: (
                    <InputAdornment position="start">
                      <PersonSearchIcon
                        fontSize="small"
                      />
                    </InputAdornment>
                  ),
                },
              }}
            />
          </Stack>

          <Typography
            variant="body2"
            color="text.secondary"
            sx={{
              minWidth: 145,
              textAlign: {
                xs: "left",
                md: "right",
              },
            }}
          >
            {visible} de {total} vehículo(s) o equipo(s)
          </Typography>
        </Stack>
      </CardContent>
    </Card>
  );
}
