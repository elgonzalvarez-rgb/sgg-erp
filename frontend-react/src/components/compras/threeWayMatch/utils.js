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

export function resultColor(result) {
  const colors = {
    CONCILIADA: "success",
    ADVERTENCIA: "warning",
    BLOQUEADA: "error",
    SIN_OC: "default",
  };

  return colors[result] || "default";
}
