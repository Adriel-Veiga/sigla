import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { NewContractForm } from "./NewContractForm";

function fillValidForm() {
  fireEvent.change(screen.getByLabelText("Número SAP"), { target: { value: "4500123456" } });
  fireEvent.change(screen.getByLabelText("Objeto do contrato"), {
    target: { value: "Manutenção predial" },
  });
  fireEvent.change(screen.getByLabelText("Valor global"), {
    target: { value: "1.250.000,00" },
  });
  fireEvent.change(screen.getByLabelText("Gerente do contrato"), {
    target: { value: "Ana Paula" },
  });
}

describe("NewContractForm", () => {
  it("blocks submit and shows errors when required fields are empty", () => {
    const onCreate = vi.fn().mockResolvedValue(undefined);
    render(<NewContractForm onCreate={onCreate} onCancel={() => undefined} />);

    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));

    expect(screen.getByText("Informe o número SAP do contrato.")).toBeTruthy();
    expect(screen.getByText("Informe o objeto do contrato.")).toBeTruthy();
    expect(screen.getByText("Informe um valor maior que zero (ex.: 1.250.000,00).")).toBeTruthy();
    expect(screen.getByText("Informe o gerente do contrato.")).toBeTruthy();
    expect(onCreate).not.toHaveBeenCalled();
  });

  it("submits trimmed values with the amount converted to cents", async () => {
    const onCreate = vi.fn().mockResolvedValue(undefined);
    render(<NewContractForm onCreate={onCreate} onCancel={() => undefined} />);

    fillValidForm();
    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));

    await waitFor(() => expect(onCreate).toHaveBeenCalledTimes(1));
    expect(onCreate).toHaveBeenCalledWith({
      sapNumber: "4500123456",
      object: "Manutenção predial",
      globalValueCents: 125_000_000,
      currency: "BRL",
      managerName: "Ana Paula",
    });
  });

  it("submits the selected currency", async () => {
    const onCreate = vi.fn().mockResolvedValue(undefined);
    render(<NewContractForm onCreate={onCreate} onCancel={() => undefined} />);

    fillValidForm();
    fireEvent.change(screen.getByLabelText("Moeda"), { target: { value: "USD" } });
    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));

    await waitFor(() => expect(onCreate).toHaveBeenCalledTimes(1));
    expect(onCreate).toHaveBeenCalledWith(expect.objectContaining({ currency: "USD" }));
  });

  it("accepts exactly the maximum global value", async () => {
    const onCreate = vi.fn().mockResolvedValue(undefined);
    render(<NewContractForm onCreate={onCreate} onCancel={() => undefined} />);

    fillValidForm();
    fireEvent.change(screen.getByLabelText("Valor global"), {
      target: { value: "900.000.000,00" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));

    await waitFor(() => expect(onCreate).toHaveBeenCalledTimes(1));
    expect(onCreate).toHaveBeenCalledWith(
      expect.objectContaining({ globalValueCents: 90_000_000_000 }),
    );
  });

  it("blocks values above the maximum", () => {
    const onCreate = vi.fn();
    render(<NewContractForm onCreate={onCreate} onCancel={() => undefined} />);

    fillValidForm();
    fireEvent.change(screen.getByLabelText("Valor global"), {
      target: { value: "900.000.000,01" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));

    expect(screen.getByText(/O valor máximo é R\$\s900\.000\.000,00\./)).toBeTruthy();
    expect(onCreate).not.toHaveBeenCalled();
  });

  it("shows the server error returned by onCreate", async () => {
    const onCreate = vi
      .fn()
      .mockRejectedValue(new Error("Já existe um contrato com este número SAP."));
    render(<NewContractForm onCreate={onCreate} onCancel={() => undefined} />);

    fillValidForm();
    fireEvent.click(screen.getByRole("button", { name: "Enviar" }));

    await waitFor(() =>
      expect(screen.getByText("Já existe um contrato com este número SAP.")).toBeTruthy(),
    );
  });
});
