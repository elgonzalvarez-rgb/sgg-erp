export function getApiErrorMessage(
  error,
  fallback =
    "No fue posible completar la operación.",
) {
  const detail =
    error?.response?.data?.detail;

  if (typeof detail === "string") {
    return detail;
  }

  if (Array.isArray(detail)) {
    return detail
      .map(
        (item) =>
          item?.msg ||
          item?.message ||
          String(item),
      )
      .join(" · ");
  }

  return (
    error?.response?.data?.error
      ?.message ||
    error?.message ||
    fallback
  );
}
