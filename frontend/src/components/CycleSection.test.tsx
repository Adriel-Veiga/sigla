import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { createCycle, updateCycleStep, updateCycleSubstep } from "../api/client";
import { buildContractDetail, buildCycle } from "../test/fixtures";
import { CycleSection } from "./CycleSection";

vi.mock("../api/client", () => ({
  createCycle: vi.fn(),
  updateCycle: vi.fn(),
  updateCycleStep: vi.fn(),
  updateCycleSubstep: vi.fn(),
}));

const onChanged = vi.fn().mockResolvedValue(undefined);

beforeEach(() => {
  vi.clearAllMocks();
});

describe("CycleSection", () => {
  it("lists the four tracking steps and their substeps", () => {
    render(<CycleSection detail={buildContractDetail()} onChanged={onChanged} />);

    expect(screen.getAllByLabelText(/Status da etapa/)).toHaveLength(4);
    expect(screen.getByText("Aprovação de NL e pagamento")).toBeTruthy();
    expect(screen.getByLabelText("Pedido")).toBeTruthy();
    expect(screen.getByLabelText("FRS")).toBeTruthy();
    expect(screen.getByLabelText("Aprovação de NL pelo gerente")).toBeTruthy();
  });

  it("sends the new status of a step and reloads the contract", async () => {
    vi.mocked(updateCycleStep).mockResolvedValue(buildCycle());
    render(<CycleSection detail={buildContractDetail()} onChanged={onChanged} />);

    fireEvent.change(screen.getByLabelText("Status da etapa RO"), {
      target: { value: "DONE" },
    });

    await waitFor(() =>
      expect(updateCycleStep).toHaveBeenCalledWith(10, "RO", { status: "DONE" }),
    );
    expect(onChanged).toHaveBeenCalled();
  });

  it("toggles a measurement substep between pending and done", async () => {
    vi.mocked(updateCycleSubstep).mockResolvedValue(buildCycle());
    render(<CycleSection detail={buildContractDetail()} onChanged={onChanged} />);

    fireEvent.click(screen.getByLabelText("FRS"));

    await waitFor(() =>
      expect(updateCycleSubstep).toHaveBeenCalledWith(10, "FRS", { status: "DONE" }),
    );
    expect(onChanged).toHaveBeenCalled();
  });

  it("opens a cycle when the competence has none", async () => {
    vi.mocked(createCycle).mockResolvedValue(buildCycle());
    render(
      <CycleSection
        detail={buildContractDetail({ cycle: null, stepsCompleted: 0 })}
        onChanged={onChanged}
      />,
    );

    expect(screen.getByText(/Ciclo de dez\/2026 não iniciado/)).toBeTruthy();

    fireEvent.click(screen.getByRole("button", { name: "Abrir ciclo" }));

    await waitFor(() => expect(createCycle).toHaveBeenCalledWith(1, { competence: "2026-12" }));
    expect(onChanged).toHaveBeenCalled();
  });

  it("shows the pending flags as checked inputs", () => {
    render(
      <CycleSection
        detail={buildContractDetail({
          cycle: buildCycle({ nfProtocolPending: true, performanceFormDone: true }),
        })}
        onChanged={onChanged}
      />,
    );

    const nfCheckbox = screen.getByLabelText("Protocolo de NF com pendência") as HTMLInputElement;
    const formCheckbox = screen.getByLabelText(
      "Formulário de desempenho preenchido",
    ) as HTMLInputElement;

    expect(nfCheckbox.checked).toBe(true);
    expect(formCheckbox.checked).toBe(true);
  });
});
