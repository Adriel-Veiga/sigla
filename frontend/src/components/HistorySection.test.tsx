import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { buildContractDetail, buildHistoryItem } from "../test/fixtures";
import { HistorySection } from "./HistorySection";

describe("HistorySection", () => {
  it("lists the competences with progress and status", () => {
    render(<HistorySection detail={buildContractDetail()} />);

    expect(screen.getByText("Histórico de competências")).toBeTruthy();
    expect(screen.getByText("2 competência(s) no contrato · 1 com a esteira concluída")).toBeTruthy();
    expect(screen.getByText("dez/2026")).toBeTruthy();
    expect(screen.getByText("nov/2026")).toBeTruthy();
    expect(screen.getByText(/7\/7 etapas/)).toBeTruthy();
  });

  it("marks the selected competence as the current one", () => {
    render(<HistorySection detail={buildContractDetail()} />);

    const current = screen.getByText("dez/2026").closest("li");

    expect(current?.textContent).toContain("atual");
    expect(screen.getByText("nov/2026").closest("li")?.textContent).not.toContain("atual");
  });

  it("links each competence to its measurement tab", () => {
    render(<HistorySection detail={buildContractDetail()} />);

    const links = screen.getAllByRole("link", { name: "Abrir medição" });

    expect(links).toHaveLength(2);
    expect(links[0]?.getAttribute("href")).toBe(
      "#/contracts/1?competence=2026-12&tab=medicao",
    );
    expect(links[1]?.getAttribute("href")).toBe(
      "#/contracts/1?competence=2026-11&tab=medicao",
    );
  });

  it("shows the pending flags of a competence", () => {
    render(
      <HistorySection
        detail={buildContractDetail({
          history: [
            buildHistoryItem({
              competence: "2026-12",
              stepsCompleted: 4,
              nfProtocolPending: true,
              performanceFormDone: false,
              smsComplianceOk: false,
              health: { level: "RED", reasons: [] },
            }),
          ],
        })}
      />,
    );

    expect(screen.getByText("NF com pendência")).toBeTruthy();
    expect(screen.getByText("Desempenho pendente")).toBeTruthy();
    expect(screen.getByText("SMS pendente")).toBeTruthy();
  });
});
