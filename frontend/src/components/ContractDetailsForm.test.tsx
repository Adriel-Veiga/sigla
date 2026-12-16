import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { buildContractDetail } from "../test/fixtures";
import { ContractDetailsForm } from "./ContractDetailsForm";

describe("ContractDetailsForm", () => {
  it("submits the cadastral payload with values converted to cents", async () => {
    const onSave = vi.fn().mockResolvedValue(undefined);
    render(<ContractDetailsForm detail={buildContractDetail()} onSave={onSave} />);

    fireEvent.click(screen.getByRole("button", { name: "Salvar alterações" }));

    await waitFor(() => expect(onSave).toHaveBeenCalledTimes(1));
    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({
        sapNumber: "SAP-4500123456",
        object: "Contrato de teste",
        globalValueCents: 12_500_000,
        managerName: "Ana Paula Ribeiro",
        adminInspector: null,
        contractorName: null,
        expectedHeadcount: 2,
        isActive: true,
      }),
    );
    expect(await screen.findByText("Dados atualizados.")).toBeTruthy();
  });

  it("blocks the submit when the global value is invalid", () => {
    const onSave = vi.fn();
    render(<ContractDetailsForm detail={buildContractDetail()} onSave={onSave} />);

    fireEvent.change(screen.getByLabelText("Valor global"), { target: { value: "0" } });
    fireEvent.click(screen.getByRole("button", { name: "Salvar alterações" }));

    expect(screen.getByText("Informe um valor maior que zero.")).toBeTruthy();
    expect(onSave).not.toHaveBeenCalled();
  });

  it("blocks values above the maximum", () => {
    const onSave = vi.fn();
    render(<ContractDetailsForm detail={buildContractDetail()} onSave={onSave} />);

    fireEvent.change(screen.getByLabelText("Valor global"), {
      target: { value: "900.000.000,01" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Salvar alterações" }));

    expect(screen.getByText(/O valor máximo é R\$\s900\.000\.000,00\./)).toBeTruthy();
    expect(onSave).not.toHaveBeenCalled();
  });

  it("accepts exactly the maximum global value", async () => {
    const onSave = vi.fn().mockResolvedValue(undefined);
    render(<ContractDetailsForm detail={buildContractDetail()} onSave={onSave} />);

    fireEvent.change(screen.getByLabelText("Valor global"), {
      target: { value: "900.000.000,00" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Salvar alterações" }));

    await waitFor(() => expect(onSave).toHaveBeenCalledTimes(1));
    expect(onSave).toHaveBeenCalledWith(
      expect.objectContaining({ globalValueCents: 90_000_000_000 }),
    );
  });

  it("shows the error returned by the save callback", async () => {
    const onSave = vi.fn().mockRejectedValue(new Error("Já existe um contrato com este número SAP."));
    render(<ContractDetailsForm detail={buildContractDetail()} onSave={onSave} />);

    fireEvent.click(screen.getByRole("button", { name: "Salvar alterações" }));

    await waitFor(() =>
      expect(screen.getByText("Já existe um contrato com este número SAP.")).toBeTruthy(),
    );
  });
});
