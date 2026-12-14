import { describe, expect, it } from "vitest";

import {
  formatCentsForInput,
  formatCompetence,
  formatCurrency,
  formatDate,
  parseCurrencyToCents,
} from "./format";

describe("parseCurrencyToCents", () => {
  it.each([
    ["1.234,56", 123_456],
    ["1234,56", 123_456],
    ["1234.56", 123_456],
    ["1.234", 123_400],
    ["1250000", 125_000_000],
    ["R$ 1.000,00", 100_000],
    ["0,01", 1],
  ])("converts %s to %i cents", (input, expected) => {
    expect(parseCurrencyToCents(input)).toBe(expected);
  });

  it.each(["", "   ", "0", "0,00", "-10,00", "abc", "1,234.56", "1.2.3"])(
    "rejects invalid input %j",
    (input) => {
      expect(parseCurrencyToCents(input)).toBeNull();
    },
  );
});

describe("formatCurrency", () => {
  it("formats cents as pt-BR currency", () => {
    const formatted = formatCurrency(123_456).replace(/\u00a0/g, " ");
    expect(formatted).toBe("R$ 1.234,56");
  });

  it("respects the contract currency", () => {
    const formatted = formatCurrency(100_000, "USD").replace(/\u00a0/g, " ");
    expect(formatted).toBe("US$ 1.000,00");
  });
});

describe("formatCompetence", () => {
  it("formats a competence as month/year", () => {
    expect(formatCompetence("2026-12")).toBe("dez/2026");
    expect(formatCompetence("2027-01")).toBe("jan/2027");
  });

  it("returns the raw value when the competence is invalid", () => {
    expect(formatCompetence("invalida")).toBe("invalida");
  });
});

describe("formatCentsForInput", () => {
  it("formats cents for a pt-BR text input", () => {
    expect(formatCentsForInput(125_000_000)).toBe("1.250.000,00");
    expect(formatCentsForInput(1)).toBe("0,01");
  });
});

describe("formatDate", () => {
  it("formats an ISO date as day/month/year", () => {
    expect(formatDate("2027-01-10")).toBe("10/01/2027");
    expect(formatDate("2027-01-10T12:00:00Z")).toBe("10/01/2027");
  });

  it("returns the raw value when the date is invalid", () => {
    expect(formatDate("invalida")).toBe("invalida");
  });
});
