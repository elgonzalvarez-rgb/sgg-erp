export function displayText(value, fallback = "") {
  if (value === null || value === undefined) return fallback;
  if (typeof value === "string" || typeof value === "number") {
    const result = String(value).trim();
    return result || fallback;
  }
  if (typeof value === "boolean") return value ? "Sí" : "No";
  if (Array.isArray(value)) {
    const result = value.map((item) => displayText(item, "")).filter(Boolean).join(", ");
    return result || fallback;
  }
  if (typeof value === "object") {
    for (const key of ["nombre","name","descripcion","description","label","titulo","title","codigo","code","slug"]) {
      const result = displayText(value[key], "");
      if (result) return result;
    }
  }
  return fallback;
}
export function userDisplayName(usuario, fallback = "Usuario") {
  return displayText(usuario?.nombre ?? usuario?.name ?? usuario?.correo ?? usuario?.email, fallback);
}
export function userRoleName(usuario, fallback = "SGG ERP") {
  return displayText(usuario?.rol ?? usuario?.role ?? usuario?.role_name ?? usuario?.rol_nombre, fallback);
}
