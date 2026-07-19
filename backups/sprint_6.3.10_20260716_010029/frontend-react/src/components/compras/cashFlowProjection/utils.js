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

export function shortDate(value) {
  if (!value) return "—";

  return new Date(
    `${value}T12:00:00`,
  ).toLocaleDateString(
    "es-CL",
    {
      day: "2-digit",
      month: "short",
    },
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
