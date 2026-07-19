import {
  formatCurrency,
} from "../../../utils/formatters";
import {
  getApiErrorMessage,
} from "../../../utils/apiErrors";


export const money = formatCurrency;
export const errorMessage =
  getApiErrorMessage;

export function currentPeriod() {
  const now = new Date();

  return `${now.getFullYear()}-${String(
    now.getMonth() + 1,
  ).padStart(2, "0")}`;
}
