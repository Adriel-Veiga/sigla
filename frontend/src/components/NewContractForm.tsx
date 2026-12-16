import { useState, type FormEvent } from "react";

import type { ContractCreatePayload } from "../api/types";
import { CURRENCIES, MAX_GLOBAL_VALUE_CENTS, maxGlobalValueLabel } from "../lib/contracts";
import { parseCurrencyToCents } from "../lib/format";
import { Field, INPUT_CLASSES } from "./ui/Field";

interface NewContractFormProps {
  onCreate: (payload: ContractCreatePayload) => Promise<void>;
  onCancel: () => void;
}

interface FormErrors {
  sapNumber?: string;
  object?: string;
  globalValue?: string;
  managerName?: string;
}

export function NewContractForm({ onCreate, onCancel }: NewContractFormProps) {
  const [sapNumber, setSapNumber] = useState("");
  const [object, setObject] = useState("");
  const [globalValue, setGlobalValue] = useState("");
  const [currency, setCurrency] = useState("BRL");
  const [managerName, setManagerName] = useState("");
  const [errors, setErrors] = useState<FormErrors>({});
  const [serverError, setServerError] = useState<string | null>(null);
  const [isSubmitting, setSubmitting] = useState(false);

  const validate = (): { nextErrors: FormErrors; valueCents: number | null } => {
    const nextErrors: FormErrors = {};
    if (!sapNumber.trim()) {
      nextErrors.sapNumber = "Informe o número SAP do contrato.";
    }
    if (!object.trim()) {
      nextErrors.object = "Informe o objeto do contrato.";
    }
    const valueCents = parseCurrencyToCents(globalValue);
    if (valueCents === null) {
      nextErrors.globalValue = "Informe um valor maior que zero (ex.: 1.250.000,00).";
    } else if (valueCents > MAX_GLOBAL_VALUE_CENTS) {
      nextErrors.globalValue = `O valor máximo é ${maxGlobalValueLabel(currency)}.`;
    }
    if (!managerName.trim()) {
      nextErrors.managerName = "Informe o gerente do contrato.";
    }
    return { nextErrors, valueCents };
  };

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const { nextErrors, valueCents } = validate();
    setErrors(nextErrors);
    setServerError(null);

    if (Object.keys(nextErrors).length > 0 || valueCents === null) {
      return;
    }

    setSubmitting(true);
    try {
      await onCreate({
        sapNumber: sapNumber.trim(),
        object: object.trim(),
        globalValueCents: valueCents,
        currency,
        managerName: managerName.trim(),
      });
    } catch (cause) {
      setServerError(
        cause instanceof Error ? cause.message : "Não foi possível cadastrar o contrato.",
      );
    } finally {
      setSubmitting(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} noValidate className="flex flex-col gap-5">
      <Field id="sapNumber" label="Número SAP" error={errors.sapNumber}>
        <input
          id="sapNumber"
          value={sapNumber}
          onChange={(event) => setSapNumber(event.target.value)}
          placeholder="Ex.: 4500123456"
          maxLength={40}
          aria-invalid={Boolean(errors.sapNumber)}
          aria-describedby={errors.sapNumber ? "sapNumber-error" : undefined}
          className={INPUT_CLASSES}
        />
      </Field>

      <Field id="object" label="Objeto do contrato" error={errors.object}>
        <input
          id="object"
          value={object}
          onChange={(event) => setObject(event.target.value)}
          placeholder="Ex.: Manutenção predial preventiva e corretiva"
          maxLength={500}
          aria-invalid={Boolean(errors.object)}
          aria-describedby={errors.object ? "object-error" : undefined}
          className={INPUT_CLASSES}
        />
      </Field>

      <div className="grid gap-4 sm:grid-cols-[2fr_1fr]">
        <Field id="globalValue" label="Valor global" error={errors.globalValue}>
          <input
            id="globalValue"
            value={globalValue}
            onChange={(event) => setGlobalValue(event.target.value)}
            placeholder="Ex.: 1.250.000,00"
            inputMode="decimal"
            aria-invalid={Boolean(errors.globalValue)}
            aria-describedby={errors.globalValue ? "globalValue-error" : undefined}
            className={INPUT_CLASSES}
          />
        </Field>

        <Field id="currency" label="Moeda">
          <select
            id="currency"
            value={currency}
            onChange={(event) => setCurrency(event.target.value)}
            className={INPUT_CLASSES}
          >
            {CURRENCIES.map((code) => (
              <option key={code} value={code}>
                {code}
              </option>
            ))}
          </select>
        </Field>
      </div>

      <Field id="managerName" label="Gerente do contrato" error={errors.managerName}>
        <input
          id="managerName"
          value={managerName}
          onChange={(event) => setManagerName(event.target.value)}
          placeholder="Ex.: Ana Paula Ribeiro"
          maxLength={120}
          aria-invalid={Boolean(errors.managerName)}
          aria-describedby={errors.managerName ? "managerName-error" : undefined}
          className={INPUT_CLASSES}
        />
      </Field>

      {serverError && (
        <p role="alert" className="rounded-xl bg-status-red/10 px-4 py-3 text-sm text-red-800">
          {serverError}
        </p>
      )}

      <div className="mt-2 flex items-center justify-end gap-3">
        <button
          type="button"
          onClick={onCancel}
          className="rounded-xl px-4 py-3 text-sm font-medium text-neutral-600 transition hover:bg-neutral-200"
        >
          Cancelar
        </button>
        <button
          type="submit"
          disabled={isSubmitting}
          className="rounded-xl bg-brand px-8 py-3 text-sm font-medium text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isSubmitting ? "Enviando..." : "Enviar"}
        </button>
      </div>
    </form>
  );
}
