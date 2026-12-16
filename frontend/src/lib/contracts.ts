import { formatCurrency } from "./format";

export const CURRENCIES = ["BRL", "USD", "EUR"];

export const MAX_GLOBAL_VALUE_CENTS = 90_000_000_000;

export function maxGlobalValueLabel(currency: string): string {
  return formatCurrency(MAX_GLOBAL_VALUE_CENTS, currency);
}
