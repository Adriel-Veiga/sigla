const MONTHS = [
  "jan",
  "fev",
  "mar",
  "abr",
  "mai",
  "jun",
  "jul",
  "ago",
  "set",
  "out",
  "nov",
  "dez",
];

const currencyFormatters = new Map<string, Intl.NumberFormat>();

export function formatCurrency(cents: number, currency = "BRL"): string {
  let formatter = currencyFormatters.get(currency);
  if (!formatter) {
    formatter = new Intl.NumberFormat("pt-BR", { style: "currency", currency });
    currencyFormatters.set(currency, formatter);
  }
  return formatter.format(cents / 100);
}

export function formatCentsForInput(cents: number): string {
  return (cents / 100).toLocaleString("pt-BR", {
    minimumFractionDigits: 2,
    maximumFractionDigits: 2,
  });
}

export function parseCurrencyToCents(rawInput: string): number | null {
  const input = rawInput.replace(/R\$/gi, "").replace(/[\s\u00a0]/g, "");
  if (!input) {
    return null;
  }

  let normalized: string;
  if (input.includes(",")) {
    normalized = input.replace(/\./g, "").replace(",", ".");
  } else if (/^\d{1,3}(\.\d{3})+$/.test(input)) {
    normalized = input.replace(/\./g, "");
  } else {
    normalized = input;
  }

  if (!/^\d+(\.\d{1,2})?$/.test(normalized)) {
    return null;
  }

  const value = Number.parseFloat(normalized);
  if (!Number.isFinite(value) || value <= 0) {
    return null;
  }

  const cents = Math.round(value * 100);
  return cents > 0 ? cents : null;
}

export function formatDate(isoDate: string): string {
  const [year, month, day] = isoDate.slice(0, 10).split("-");
  if (!year || !month || !day) {
    return isoDate;
  }
  return `${day}/${month}/${year}`;
}

export function formatCompetence(competence: string): string {
  const [year, month] = competence.split("-");
  const monthLabel = MONTHS[Number.parseInt(month ?? "", 10) - 1];
  if (!year || !monthLabel) {
    return competence;
  }
  return `${monthLabel}/${year}`;
}
