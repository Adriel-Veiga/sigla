import { render, screen } from "@testing-library/react";
import { describe, expect, it } from "vitest";

import { StatusPill } from "./StatusPill";

describe("StatusPill", () => {
  it.each([
    ["GREEN", "Em dia"],
    ["YELLOW", "Atenção"],
    ["RED", "Crítico"],
  ] as const)("renders the %s label", (level, label) => {
    render(<StatusPill level={level} />);

    expect(screen.getByText(label)).toBeTruthy();
  });

  it("shows the pending reasons as a tooltip", () => {
    render(
      <StatusPill
        level="YELLOW"
        reasons={[{ code: "CYCLE_INCOMPLETE", severity: "WARNING", message: "3 de 4 etapas" }]}
      />,
    );

    expect(screen.getByTitle("3 de 4 etapas")).toBeTruthy();
  });
});
