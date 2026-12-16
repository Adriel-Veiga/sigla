import { describe, expect, it } from "vitest";

import { contractPath, parseRoute } from "./router";

describe("parseRoute", () => {
  it("returns the dashboard for empty or unknown hashes", () => {
    expect(parseRoute("")).toEqual({ name: "dashboard" });
    expect(parseRoute("#/")).toEqual({ name: "dashboard" });
    expect(parseRoute("#/qualquer-coisa")).toEqual({ name: "dashboard" });
  });

  it("parses the login route", () => {
    expect(parseRoute("#/login")).toEqual({ name: "login" });
  });

  it("parses a contract route with defaults", () => {
    expect(parseRoute("#/contracts/42")).toEqual({
      name: "contract",
      contractId: 42,
      competence: null,
      tab: "dados",
    });
  });

  it("parses competence and tab from the query string", () => {
    expect(parseRoute("#/contracts/42?competence=2026-11&tab=medicao")).toEqual({
      name: "contract",
      contractId: 42,
      competence: "2026-11",
      tab: "medicao",
    });
  });

  it("accepts the history tab", () => {
    expect(parseRoute("#/contracts/42?tab=historico")).toMatchObject({
      name: "contract",
      tab: "historico",
    });
  });

  it("falls back to the first tab when the tab is invalid", () => {
    const route = parseRoute("#/contracts/7?tab=inexistente");

    expect(route).toMatchObject({ name: "contract", tab: "dados" });
  });
});

describe("contractPath", () => {
  it("builds the default contract path", () => {
    expect(contractPath(42)).toBe("#/contracts/42");
  });

  it("includes competence and non-default tab", () => {
    expect(contractPath(42, { competence: "2026-11", tab: "medicao" })).toBe(
      "#/contracts/42?competence=2026-11&tab=medicao",
    );
  });

  it("omits the default tab", () => {
    expect(contractPath(42, { competence: "2026-11", tab: "dados" })).toBe(
      "#/contracts/42?competence=2026-11",
    );
  });
});
