import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { RegisterPage } from "./RegisterPage";

const VALID = {
  name: "Dono do SIGLA",
  email: "dono@example.com",
  password: "senha-forte",
};

function fillForm(overrides: Partial<typeof VALID> = {}) {
  const values = { ...VALID, ...overrides };
  fireEvent.change(screen.getByLabelText("Nome"), { target: { value: values.name } });
  fireEvent.change(screen.getByLabelText("E-mail"), { target: { value: values.email } });
  fireEvent.change(screen.getByLabelText("Senha"), { target: { value: values.password } });
  fireEvent.change(screen.getByLabelText("Confirmar senha"), {
    target: { value: values.password },
  });
}

describe("RegisterPage", () => {
  it("creates the account with normalized values", async () => {
    const onRegister = vi.fn().mockResolvedValue(undefined);
    render(<RegisterPage onRegister={onRegister} />);

    fillForm({ name: "  Dono do SIGLA  ", email: "DONO@example.com" });
    fireEvent.click(screen.getByRole("button", { name: "Criar conta" }));

    await waitFor(() =>
      expect(onRegister).toHaveBeenCalledWith("Dono do SIGLA", "dono@example.com", "senha-forte"),
    );
  });

  it("blocks short passwords before calling the API", async () => {
    const onRegister = vi.fn();
    render(<RegisterPage onRegister={onRegister} />);

    fillForm({ password: "curta" });
    fireEvent.click(screen.getByRole("button", { name: "Criar conta" }));

    expect((await screen.findByRole("alert")).textContent).toBe(
      "A senha precisa ter pelo menos 8 caracteres.",
    );
    expect(onRegister).not.toHaveBeenCalled();
  });

  it("blocks mismatched passwords before calling the API", async () => {
    const onRegister = vi.fn();
    render(<RegisterPage onRegister={onRegister} />);

    fillForm();
    fireEvent.change(screen.getByLabelText("Confirmar senha"), {
      target: { value: "outra-senha" },
    });
    fireEvent.click(screen.getByRole("button", { name: "Criar conta" }));

    expect((await screen.findByRole("alert")).textContent).toBe("As senhas não conferem.");
    expect(onRegister).not.toHaveBeenCalled();
  });

  it("shows the error returned by the API", async () => {
    const onRegister = vi
      .fn()
      .mockRejectedValue(new Error("A conta do SIGLA já foi criada. Faça login."));
    render(<RegisterPage onRegister={onRegister} />);

    fillForm();
    fireEvent.click(screen.getByRole("button", { name: "Criar conta" }));

    expect(
      await screen.findByText("A conta do SIGLA já foi criada. Faça login."),
    ).toBeTruthy();
  });
});
