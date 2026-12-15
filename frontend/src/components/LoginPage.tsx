import { useState, type FormEvent } from "react";

import { toErrorMessage } from "../lib/errors";
import { Field, INPUT_CLASSES } from "./ui/Field";

interface LoginPageProps {
  onLogin: (email: string, password: string) => Promise<unknown>;
}

export function LoginPage({ onLogin }: LoginPageProps) {
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isSubmitting, setSubmitting] = useState(false);

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    setError(null);
    setSubmitting(true);
    try {
      await onLogin(email.trim(), password);
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível entrar."));
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <div className="flex min-h-screen items-center justify-center bg-sidebar px-5 py-12">
      <main className="w-full max-w-md rounded-3xl bg-white p-8 shadow-xl sm:p-10">
        <p className="text-xs font-medium uppercase tracking-[0.3em] text-brand">SIGLA</p>
        <h1 className="mt-3 text-2xl font-light tracking-wide text-neutral-900">
          Gestão de contratos
        </h1>
        <p className="mt-1 text-sm text-neutral-500">
          Entre com sua conta institucional para ver sua carteira.
        </p>

        <form onSubmit={handleSubmit} noValidate className="mt-8 flex flex-col gap-5">
          <Field id="loginEmail" label="E-mail">
            <input
              id="loginEmail"
              type="email"
              autoComplete="username"
              value={email}
              onChange={(event) => setEmail(event.target.value)}
              placeholder="nome@instituicao.gov.br"
              maxLength={160}
              className={INPUT_CLASSES}
            />
          </Field>

          <Field id="loginPassword" label="Senha">
            <input
              id="loginPassword"
              type="password"
              autoComplete="current-password"
              value={password}
              onChange={(event) => setPassword(event.target.value)}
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
            disabled={isSubmitting || !email.trim() || !password}
            className="rounded-xl bg-brand px-6 py-3 text-sm font-medium text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-60"
          >
            {isSubmitting ? "Entrando..." : "Entrar"}
          </button>
        </form>
      </main>
    </div>
  );
}
