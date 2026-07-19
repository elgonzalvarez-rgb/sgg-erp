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

export function currentYearMonth() {
  const now = new Date();

  return {
    year: now.getFullYear(),
    month: now.getMonth() + 1,
  };
}

export function controlColor(status) {
  const colors = {
    NORMAL: "success",
    ALERTA: "warning",
    EXCEDIDO: "error",
  };

  return colors[status] || "default";
}

export function errorMessage(error) {
  return (
    error?.response?.data?.error?.message ||
    error?.response?.data?.detail ||
    error?.message ||
    "No fue posible completar la operación."
  );
}
