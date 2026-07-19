import {
  formatCurrency,
  formatDate,
} from "../../../utils/formatters";
import {
  getApiErrorMessage,
} from "../../../utils/apiErrors";


export const money = formatCurrency;

export function shortDate(value) {
  if (!value) {
    return "—";
  }

  return formatDate(
    `${value}T12:00:00`,
    {
      day: "2-digit",
      month: "short",
    },
  );
}

export const errorMessage =
  getApiErrorMessage;
