export function money(value) {
  return Number(value || 0).toLocaleString(
    "es-CL",
    {
      style: "currency",
      currency: "CLP",
      maximumFractionDigits: 0,
    },
  );
}

export function formatDate(value) {
  if (!value) {
    return "—";
  }

  return new Date(value).toLocaleDateString(
    "es-CL",
  );
}

export function errorMessage(error) {
  return (
    error?.response?.data?.error?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    "No fue posible completar la operación."
  );
}

export function stateColor(state) {
  const colors = {
    PENDIENTE: "warning",
    PARCIAL: "info",
    PAGADA: "success",
    VENCIDA: "error",
    ANULADA: "default",
  };

  return colors[state] || "default";
}
