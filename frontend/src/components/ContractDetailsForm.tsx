import { useState, type FormEvent } from "react";

import type { ContractDetail, ContractUpdatePayload } from "../api/types";
import { CURRENCIES, MAX_GLOBAL_VALUE_CENTS, maxGlobalValueLabel } from "../lib/contracts";
import { formatCentsForInput, parseCurrencyToCents } from "../lib/format";
import { Field, INPUT_CLASSES } from "./ui/Field";

interface ContractDetailsFormProps {
  detail: ContractDetail;
  onSave: (payload: ContractUpdatePayload) => Promise<void>;
}

type FormState = {
  sapNumber: string;
  object: string;
  globalValue: string;
  currency: string;
  managerName: string;
  adminInspector: string;
  technicalInspector: string;
  contractorName: string;
  prepostoName: string;
  prepostoEmail: string;
  prepostoPhone: string;
  smsRequired: boolean;
  expectedHeadcount: string;
  isActive: boolean;
};

function toNullable(value: string): string | null {
  const trimmed = value.trim();
  return trimmed ? trimmed : null;
}

export function ContractDetailsForm({ detail, onSave }: ContractDetailsFormProps) {
  const [form, setForm] = useState<FormState>({
    sapNumber: detail.sapNumber,
    object: detail.object,
    globalValue: formatCentsForInput(detail.globalValueCents),
    currency: detail.currency,
    managerName: detail.managerName,
    adminInspector: detail.adminInspector ?? "",
    technicalInspector: detail.technicalInspector ?? "",
    contractorName: detail.contractorName ?? "",
    prepostoName: detail.prepostoName ?? "",
    prepostoEmail: detail.prepostoEmail ?? "",
    prepostoPhone: detail.prepostoPhone ?? "",
    smsRequired: detail.smsRequired,
    expectedHeadcount: String(detail.expectedHeadcount),
    isActive: detail.isActive,
  });
  const [errors, setErrors] = useState<Record<string, string>>({});
  const [serverError, setServerError] = useState<string | null>(null);
  const [feedback, setFeedback] = useState<string | null>(null);
  const [isSaving, setSaving] = useState(false);

  function update<K extends keyof FormState>(key: K, value: FormState[K]) {
    setForm((previous) => ({ ...previous, [key]: value }));
    setFeedback(null);
  }

  const handleSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    const nextErrors: Record<string, string> = {};
    if (!form.sapNumber.trim()) {
      nextErrors.sapNumber = "Informe o número SAP.";
    }
    if (!form.object.trim()) {
      nextErrors.object = "Informe o objeto do contrato.";
    }
    if (!form.managerName.trim()) {
      nextErrors.managerName = "Informe o gerente do contrato.";
    }
    const valueCents = parseCurrencyToCents(form.globalValue);
    if (valueCents === null) {
      nextErrors.globalValue = "Informe um valor maior que zero.";
    } else if (valueCents > MAX_GLOBAL_VALUE_CENTS) {
      nextErrors.globalValue = `O valor máximo é ${maxGlobalValueLabel(form.currency)}.`;
    }
    const headcount = Number.parseInt(form.expectedHeadcount, 10);
    if (!Number.isInteger(headcount) || headcount < 0) {
      nextErrors.expectedHeadcount = "Informe um número inteiro maior ou igual a zero.";
    }

    setErrors(nextErrors);
    setServerError(null);
    setFeedback(null);
    if (Object.keys(nextErrors).length > 0 || valueCents === null) {
      return;
    }

    setSaving(true);
    try {
      await onSave({
        sapNumber: form.sapNumber.trim(),
        object: form.object.trim(),
        globalValueCents: valueCents,
        currency: form.currency,
        managerName: form.managerName.trim(),
        adminInspector: toNullable(form.adminInspector),
        technicalInspector: toNullable(form.technicalInspector),
        contractorName: toNullable(form.contractorName),
        prepostoName: toNullable(form.prepostoName),
        prepostoEmail: toNullable(form.prepostoEmail),
        prepostoPhone: toNullable(form.prepostoPhone),
        smsRequired: form.smsRequired,
        expectedHeadcount: headcount,
        isActive: form.isActive,
      });
      setFeedback("Dados atualizados.");
    } catch (cause) {
      setServerError(cause instanceof Error ? cause.message : "Não foi possível salvar os dados.");
    } finally {
      setSaving(false);
    }
  };

  return (
    <form onSubmit={handleSubmit} noValidate className="space-y-8">
      <section>
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-neutral-500">
          Identificação
        </h3>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field id="detailSap" label="Número SAP" error={errors.sapNumber}>
            <input
              id="detailSap"
              value={form.sapNumber}
              onChange={(event) => update("sapNumber", event.target.value)}
              maxLength={40}
              aria-invalid={Boolean(errors.sapNumber)}
              className={INPUT_CLASSES}
            />
          </Field>
          <Field id="detailManager" label="Gerente do contrato" error={errors.managerName}>
            <input
              id="detailManager"
              value={form.managerName}
              onChange={(event) => update("managerName", event.target.value)}
              maxLength={120}
              aria-invalid={Boolean(errors.managerName)}
              className={INPUT_CLASSES}
            />
          </Field>
          <div className="sm:col-span-2">
            <Field id="detailObject" label="Objeto" error={errors.object}>
              <input
                id="detailObject"
                value={form.object}
                onChange={(event) => update("object", event.target.value)}
                maxLength={500}
                aria-invalid={Boolean(errors.object)}
                className={INPUT_CLASSES}
              />
            </Field>
          </div>
          <Field id="detailValue" label="Valor global" error={errors.globalValue}>
            <input
              id="detailValue"
              value={form.globalValue}
              onChange={(event) => update("globalValue", event.target.value)}
              inputMode="decimal"
              aria-invalid={Boolean(errors.globalValue)}
              className={INPUT_CLASSES}
            />
          </Field>
          <Field id="detailCurrency" label="Moeda">
            <select
              id="detailCurrency"
              value={form.currency}
              onChange={(event) => update("currency", event.target.value)}
              className={INPUT_CLASSES}
            >
              {CURRENCIES.map((currency) => (
                <option key={currency} value={currency}>
                  {currency}
                </option>
              ))}
            </select>
          </Field>
        </div>
      </section>

      <section>
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-neutral-500">
          Responsáveis
        </h3>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field id="detailAdminInspector" label="Fiscal administrativo">
            <input
              id="detailAdminInspector"
              value={form.adminInspector}
              onChange={(event) => update("adminInspector", event.target.value)}
              maxLength={120}
              className={INPUT_CLASSES}
            />
          </Field>
          <Field id="detailTechnicalInspector" label="Fiscal técnico">
            <input
              id="detailTechnicalInspector"
              value={form.technicalInspector}
              onChange={(event) => update("technicalInspector", event.target.value)}
              maxLength={120}
              className={INPUT_CLASSES}
            />
          </Field>
        </div>
      </section>

      <section>
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-neutral-500">
          Contratada e preposto
        </h3>
        <div className="grid gap-4 sm:grid-cols-2">
          <Field id="detailContractor" label="Contratada">
            <input
              id="detailContractor"
              value={form.contractorName}
              onChange={(event) => update("contractorName", event.target.value)}
              maxLength={160}
              className={INPUT_CLASSES}
            />
          </Field>
          <Field id="detailPreposto" label="Preposto">
            <input
              id="detailPreposto"
              value={form.prepostoName}
              onChange={(event) => update("prepostoName", event.target.value)}
              maxLength={120}
              className={INPUT_CLASSES}
            />
          </Field>
          <Field id="detailPrepostoEmail" label="E-mail do preposto">
            <input
              id="detailPrepostoEmail"
              type="email"
              value={form.prepostoEmail}
              onChange={(event) => update("prepostoEmail", event.target.value)}
              maxLength={160}
              className={INPUT_CLASSES}
            />
          </Field>
          <Field id="detailPrepostoPhone" label="Telefone do preposto">
            <input
              id="detailPrepostoPhone"
              value={form.prepostoPhone}
              onChange={(event) => update("prepostoPhone", event.target.value)}
              maxLength={40}
              className={INPUT_CLASSES}
            />
          </Field>
        </div>
      </section>

      <section>
        <h3 className="mb-4 text-sm font-semibold uppercase tracking-wide text-neutral-500">
          Conformidade
        </h3>
        <div className="grid gap-4 sm:grid-cols-2 sm:items-start">
          <Field id="detailHeadcount" label="Efetivo previsto" error={errors.expectedHeadcount}>
            <input
              id="detailHeadcount"
              type="number"
              min={0}
              step={1}
              value={form.expectedHeadcount}
              onChange={(event) => update("expectedHeadcount", event.target.value)}
              aria-invalid={Boolean(errors.expectedHeadcount)}
              className={INPUT_CLASSES}
            />
          </Field>
          <div className="flex flex-col gap-3 pt-6">
            <label className="flex items-center gap-2 text-sm text-neutral-700">
              <input
                type="checkbox"
                checked={form.smsRequired}
                onChange={(event) => update("smsRequired", event.target.checked)}
                className="h-4 w-4 accent-brand"
              />
              Exige acompanhamento de SMS
            </label>
            <label className="flex items-center gap-2 text-sm text-neutral-700">
              <input
                type="checkbox"
                checked={form.isActive}
                onChange={(event) => update("isActive", event.target.checked)}
                className="h-4 w-4 accent-brand"
              />
              Contrato ativo
            </label>
          </div>
        </div>
      </section>

      {serverError && (
        <p role="alert" className="rounded-xl bg-status-red/10 px-4 py-3 text-sm text-red-800">
          {serverError}
        </p>
      )}

      <div className="flex items-center gap-4">
        <button
          type="submit"
          disabled={isSaving}
          className="rounded-xl bg-brand px-6 py-3 text-sm font-medium text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isSaving ? "Salvando..." : "Salvar alterações"}
        </button>
        {feedback && <span className="text-sm text-emerald-800">{feedback}</span>}
      </div>
    </form>
  );
}
