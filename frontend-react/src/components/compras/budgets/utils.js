import {
  formatCurrency,
} from "../../../utils/formatters";
import {
  getApiErrorMessage,
} from "../../../utils/apiErrors";


export const money = formatCurrency;
export const errorMessage =
  getApiErrorMessage;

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
