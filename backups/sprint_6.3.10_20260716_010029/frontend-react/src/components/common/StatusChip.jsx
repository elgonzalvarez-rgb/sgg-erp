import { Chip } from "@mui/material";


const DEFAULT_COLORS = {
  ACTIVO: "success",
  CONTABILIZADO: "success",
  APROBADA: "success",
  COMPLETO: "success",
  BORRADOR: "warning",
  PENDIENTE: "warning",
  PENDIENTE_APROBACION: "warning",
  ALERTA: "warning",
  ANULADO: "default",
  ANULADA: "default",
  INACTIVO: "default",
  RECHAZADA: "error",
  BLOQUEADA: "error",
  EXCEDIDO: "error",
};


export default function StatusChip({
  value,
  colors = DEFAULT_COLORS,
  size = "small",
  ...props
}) {
  return (
    <Chip
      size={size}
      color={colors[value] || "default"}
      label={value || "SIN ESTADO"}
      {...props}
    />
  );
}
