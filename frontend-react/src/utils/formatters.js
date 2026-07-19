export function formatCurrency(
  value,
  {
    locale = "es-CL",
    currency = "CLP",
    maximumFractionDigits = 0,
  } = {},
) {
  return Number(value || 0).toLocaleString(
    locale,
    {
      style: "currency",
      currency,
      maximumFractionDigits,
    },
  );
}

export function formatDate(
  value,
  options = {},
) {
  if (!value) {
    return "—";
  }

  return new Date(value).toLocaleDateString(
    "es-CL",
    options,
  );
}
