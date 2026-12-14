import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { beforeEach, describe, expect, it, vi } from "vitest";

import { createEmployee, updateEmployee } from "../api/client";
import { buildContractDetail, buildEmployee } from "../test/fixtures";
import { TeamSection } from "./TeamSection";

vi.mock("../api/client", () => ({
  createEmployee: vi.fn(),
  updateEmployee: vi.fn(),
  deleteEmployee: vi.fn(),
}));

const onChanged = vi.fn().mockResolvedValue(undefined);

beforeEach(() => {
  vi.clearAllMocks();
});

describe("TeamSection", () => {
  it("adds a collaborator and reloads the contract", async () => {
    vi.mocked(createEmployee).mockResolvedValue(buildEmployee());
    render(<TeamSection detail={buildContractDetail()} onChanged={onChanged} />);

    fireEvent.change(screen.getByLabelText("Nome do colaborador"), {
      target: { value: "João Técnico" },
    });
    fireEvent.change(screen.getByLabelText("Função"), { target: { value: "Técnico" } });
    fireEvent.click(screen.getByRole("button", { name: "Adicionar" }));

    await waitFor(() =>
      expect(createEmployee).toHaveBeenCalledWith(1, { name: "João Técnico", role: "Técnico" }),
    );
    expect(onChanged).toHaveBeenCalled();
  });

  it("requires a name before adding", () => {
    render(<TeamSection detail={buildContractDetail()} onChanged={onChanged} />);

    fireEvent.click(screen.getByRole("button", { name: "Adicionar" }));

    expect(screen.getByText("Informe o nome do colaborador.")).toBeTruthy();
    expect(createEmployee).not.toHaveBeenCalled();
  });

  it("toggles a document checklist item", async () => {
    vi.mocked(updateEmployee).mockResolvedValue(buildEmployee({ asoDone: true }));
    render(<TeamSection detail={buildContractDetail()} onChanged={onChanged} />);

    fireEvent.click(screen.getByLabelText("ASO"));

    await waitFor(() => expect(updateEmployee).toHaveBeenCalledWith(100, { asoDone: true }));
    expect(onChanged).toHaveBeenCalled();
  });

  it("shows the headcount summary", () => {
    render(<TeamSection detail={buildContractDetail()} onChanged={onChanged} />);

    expect(screen.getByText(/Efetivo alocado:/)).toBeTruthy();
    expect(screen.getByText("1 com documentação incompleta")).toBeTruthy();
  });
});
