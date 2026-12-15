import { fireEvent, render, screen, waitFor } from "@testing-library/react";
import { describe, expect, it, vi } from "vitest";

import { LoginPage } from "./LoginPage";

describe("LoginPage", () => {
  it("sends the credentials to the login callback", async () => {
    const onLogin = vi.fn().mockResolvedValue(undefined);
    render(<LoginPage onLogin={onLogin} />);

    fireEvent.change(screen.getByLabelText("E-mail"), {
      target: { value: "fiscal@sigla.local" },
    });
    fireEvent.change(screen.getByLabelText("Senha"), { target: { value: "sigla-fiscal" } });
    fireEvent.click(screen.getByRole("button", { name: "Entrar" }));

    await waitFor(() =>
      expect(onLogin).toHaveBeenCalledWith("fiscal@sigla.local", "sigla-fiscal"),
    );
  });

  it("keeps the submit disabled until both fields are filled", () => {
    render(<LoginPage onLogin={vi.fn()} />);

    const submit = screen.getByRole("button", { name: "Entrar" }) as HTMLButtonElement;

    expect(submit.disabled).toBe(true);

    fireEvent.change(screen.getByLabelText("E-mail"), {
      target: { value: "fiscal@sigla.local" },
    });

    expect(submit.disabled).toBe(true);

    fireEvent.change(screen.getByLabelText("Senha"), { target: { value: "segredo" } });

    expect(submit.disabled).toBe(false);
  });

  it("shows the error returned by the login callback", async () => {
    const onLogin = vi.fn().mockRejectedValue(new Error("E-mail ou senha inválidos."));
    render(<LoginPage onLogin={onLogin} />);

    fireEvent.change(screen.getByLabelText("E-mail"), {
      target: { value: "fiscal@sigla.local" },
    });
    fireEvent.change(screen.getByLabelText("Senha"), { target: { value: "errada" } });
    fireEvent.click(screen.getByRole("button", { name: "Entrar" }));

    expect(await screen.findByText("E-mail ou senha inválidos.")).toBeTruthy();
  });
});
