import { useState, type FormEvent } from "react";

import { toErrorMessage } from "../lib/errors";
import { Field, INPUT_CLASSES } from "./ui/Field";

interface RegisterPageProps {
  onRegister: (name: string, email: string, password: string) => Promise<unknown>;
}

const MIN_PASSWORD_LENGTH = 8;

export function RegisterPage({ onRegister }: RegisterPageProps) {
  const [name, setName] = useState("");
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [confirmation, setConfirmation] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);

    if (password.length < MIN_PASSWORD_LENGTH) {
      setError(`A senha precisa ter pelo menos ${MIN_PASSWORD_LENGTH} caracteres.`);
      return;
    }
    if (password !== confirmation) {
      setError("As senhas não conferem.");
      return;
    }

    setSubmitting(true);
    try {
      await onRegister(name.trim(), email.trim().toLowerCase(), password);
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível criar a conta."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-sidebar px-5 py-12">
      <main className="w-full max-w-md rounded-3xl bg-white p-8 shadow-xl sm:p-10">
        <p className="text-xs font-medium uppercase tracking-[0.3em] text-brand">SIGLA</p>
        <h1 className="mt-3 text-2xl font-light tracking-wide text-neutral-900">Criar conta</h1>
        <p className="mt-1 text-sm text-neutral-500">
          Primeiro acesso ao SIGLA. Esta será a única conta do sistema.
        </p>

        <form onSubmit={handleSubmit} noValidate className="mt-8 flex flex-col gap-5">
          <Field id="registerName" label="Nome">
            <input
              id="registerName"
              type="text"
              autoComplete="name"
              value={name}
              onChange={(event) => setName(event.target.value)}
              placeholder="Seu nome"
              maxLength={120}
              className={INPUT_CLASSES}
            />
          </Field>

          <Field id="registerEmail" label="E-mail">
            <input
              id="registerEmail"
              type="email"
              autoComplete="username"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="nome@instituicao.gov.br"
              maxLength={160}
              className={INPUT_CLASSES}
            />
          </Field>

          <Field id="registerPassword" label="Senha">
            <input
              id="registerPassword"
              type="password"
              autoComplete="new-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
              maxLength={200}
              className={INPUT_CLASSES}
            />
          </Field>

          <Field id="registerConfirmation" label="Confirmar senha">
            <input
              id="registerConfirmation"
              type="password"
              autoComplete="new-password"
              value={confirmation}
              onChange={(event) => setConfirmation(event.target.value)}
              maxLength={200}
              className={INPUT_CLASSES}
            />
          </Field>

          {error && (
            <p role="alert" className="rounded-xl bg-status-red/10 px-4 py-3 text-sm text-red-800">
              {error}
            </p>
          )}

          <button
            type="submit"
            disabled={
              isSubmitting || !name.trim() || !email.trim() || !password || !confirmation
            }
            className="rounded-xl bg-brand px-6 py-3 text-sm font-medium text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSubmitting ? "Criando conta..." : "Criar conta"}
          </button>
        </form>

        <p className="mt-6 text-xs text-neutral-500">
          A senha deve ter pelo menos {MIN_PASSWORD_LENGTH} caracteres.
        </p>
      </main>
    </div>
  );
}
