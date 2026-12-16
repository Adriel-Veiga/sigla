import { useState } from "react";

import { createCycle, updateCycle, updateCycleStep, updateCycleSubstep } from "../api/client";
import type {
  ContractDetail,
  CycleUpdatePayload,
  StepStatus,
  SubstepStatus,
} from "../api/types";
import { STEP_STATUS_OPTIONS } from "../lib/cycle";
import { toErrorMessage } from "../lib/errors";
import { formatCompetence, formatDate } from "../lib/format";
import { contractPath } from "../lib/router";
import { Field, INPUT_CLASSES } from "./ui/Field";

interface CycleSectionProps {
  detail: ContractDetail;
  onChanged: () => Promise<void>;
}

export function CycleSection({ detail, onChanged }: CycleSectionProps) {
  const [error, setError] = useState<string | null>(null);
  const [isWorking, setWorking] = useState(false);
  const [pendingStep, setPendingStep] = useState<string | null>(null);

  const cycle = detail.cycle;
  const competences = Array.from(new Set([...detail.competences, detail.competence])).sort();

  const handleCreateCycle = async () => {
    setWorking(true);
    setError(null);
    try {
      const created = await createCycle(detail.id, cycle ? {} : { competence: detail.competence });
      if (created.competence === detail.competence) {
        await onChanged();
      } else {
        window.location.hash = contractPath(detail.id, {
          competence: created.competence,
          tab: "medicao",
        });
      }
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível abrir o ciclo."));
    } finally {
      setWorking(false);
    }
  };

  const handleCycleUpdate = async (payload: CycleUpdatePayload) => {
    if (!cycle) {
      return;
    }
    setError(null);
    try {
      await updateCycle(cycle.id, payload);
      await onChanged();
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível atualizar o ciclo."));
    }
  };

  const handleStepChange = async (stepKey: string, status: StepStatus) => {
    if (!cycle) {
      return;
    }
    setPendingStep(stepKey);
    setError(null);
    try {
      await updateCycleStep(cycle.id, stepKey, { status });
      await onChanged();
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível atualizar a etapa."));
    } finally {
      setPendingStep(null);
    }
  };

  const handleSubstepChange = async (substepKey: string, status: SubstepStatus) => {
    if (!cycle) {
      return;
    }
    setPendingStep(substepKey);
    setError(null);
    try {
      await updateCycleSubstep(cycle.id, substepKey, { status });
      await onChanged();
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível atualizar o subitem."));
    } finally {
      setPendingStep(null);
    }
  };

  const progress = detail.stepsTotal > 0 ? (detail.stepsCompleted / detail.stepsTotal) * 100 : 0;

  return (
    <section className="space-y-6">
      <header className="flex flex-wrap items-end justify-between gap-4">
        <div>
          <h2 className="text-lg font-medium">Medição mensal</h2>
          <p className="mt-1 text-sm text-neutral-600">
            {detail.stepsCompleted}/{detail.stepsTotal} etapas concluídas
          </p>
          <div className="mt-2 h-2 w-56 overflow-hidden rounded-full bg-neutral-200">
            <div className="h-full rounded-full bg-brand" style={{ width: `${progress}%` }} />
          </div>
        </div>

        <div className="flex flex-wrap items-end gap-3">
          <Field id="competence" label="Competência">
            <select
              id="competence"
              value={detail.competence}
              onChange={(event) => {
                window.location.hash = contractPath(detail.id, {
                  competence: event.target.value,
                  tab: "medicao",
                });
              }}
              className={INPUT_CLASSES}
            >
              {competences.map((competence) => (
                <option key={competence} value={competence}>
                  {formatCompetence(competence)}
                </option>
              ))}
            </select>
          </Field>
          <button
            type="button"
            onClick={() => void handleCreateCycle()}
            disabled={isWorking}
            className="rounded-xl border border-brand px-4 py-3 text-sm font-medium text-brand transition hover:bg-brand/5 disabled:opacity-60"
          >
            {cycle ? "Abrir próximo ciclo" : "Abrir ciclo"}
          </button>
        </div>
      </header>

      {error && (
        <p role="alert" className="rounded-xl bg-status-red/10 px-4 py-3 text-sm text-red-800">
          {error}
        </p>
      )}

      {!cycle ? (
        <div className="rounded-2xl border border-dashed border-neutral-300 px-6 py-8">
          <p className="text-base font-medium">
            Ciclo de {formatCompetence(detail.competence)} não iniciado
          </p>
          <p className="mt-1 text-sm text-neutral-600">
            Abra o ciclo para acompanhar as etapas de RO, relatório, medição e aprovação de NL e
            pagamento.
          </p>
        </div>
      ) : (
        <>
          <div className="grid gap-5 rounded-2xl bg-surface p-5 sm:grid-cols-2">
            <div className="flex flex-col gap-3">
              <label className="flex items-center gap-2 text-sm text-neutral-700">
                <input
                  type="checkbox"
                  checked={cycle.performanceFormDone}
                  onChange={(event) =>
                    void handleCycleUpdate({ performanceFormDone: event.target.checked })
                  }
                  className="h-4 w-4 accent-brand"
                />
                Formulário de desempenho preenchido
              </label>
            </div>

            <div className="grid gap-3 sm:grid-cols-2">
              <Field id="dueDate" label="Prazo de pagamento">
                <input
                  id="dueDate"
                  type="date"
                  value={cycle.dueDate}
                  onChange={(event) => {
                    if (event.target.value) {
                      void handleCycleUpdate({ dueDate: event.target.value });
                    }
                  }}
                  className={INPUT_CLASSES}
                />
              </Field>
              <Field id="smsCompliance" label="Requisito de SMS">
                <select
                  id="smsCompliance"
                  value={
                    cycle.smsComplianceOk === null
                      ? "unknown"
                      : cycle.smsComplianceOk
                        ? "ok"
                        : "pending"
                  }
                  disabled={!detail.smsRequired}
                  onChange={(event) => {
                    const value = event.target.value;
                    void handleCycleUpdate({
                      smsComplianceOk: value === "unknown" ? null : value === "ok",
                    });
                  }}
                  className={`${INPUT_CLASSES} disabled:opacity-50`}
                >
                  <option value="unknown">Não avaliado</option>
                  <option value="ok">Conforme</option>
                  <option value="pending">Pendente</option>
                </select>
              </Field>
            </div>
          </div>

          <ol className="space-y-2">
            {cycle.steps.map((step) => (
              <li key={step.key} className="space-y-3 rounded-xl bg-surface px-4 py-3">
                <div className="flex flex-wrap items-center justify-between gap-3">
                  <div className="flex items-center gap-3">
                    <span className="flex h-7 w-7 items-center justify-center rounded-full bg-white text-xs font-semibold text-neutral-600">
                      {step.position + 1}
                    </span>
                    <div>
                      <p className="text-sm font-medium">{step.label}</p>
                      <p className="text-xs text-neutral-500">
                        {step.completedAt
                          ? `Concluída em ${formatDate(step.completedAt)}`
                          : "Ainda não concluída"}
                      </p>
                    </div>
                  </div>

                  <select
                    aria-label={`Status da etapa ${step.label}`}
                    value={step.status}
                    disabled={pendingStep === step.key}
                    onChange={(event) =>
                      void handleStepChange(step.key, event.target.value as StepStatus)
                    }
                    className="rounded-lg border border-neutral-300 bg-white px-3 py-1.5 text-xs"
                  >
                    {STEP_STATUS_OPTIONS.map((option) => (
                      <option key={option.value} value={option.value}>
                        {option.label}
                      </option>
                    ))}
                  </select>
                </div>

                {step.substeps.length > 0 && (
                  <div className="ml-10 flex flex-wrap gap-x-6 gap-y-2">
                    {step.substeps.map((substep) => (
                      <label
                        key={substep.key}
                        className="flex items-center gap-2 text-xs text-neutral-700"
                      >
                        <input
                          type="checkbox"
                          checked={substep.status === "DONE"}
                          disabled={pendingStep === substep.key}
                          onChange={(event) =>
                            void handleSubstepChange(
                              substep.key,
                              event.target.checked ? "DONE" : "PENDING",
                            )
                          }
                          className="h-4 w-4 accent-brand"
                        />
                        {substep.label}
                      </label>
                    ))}
                  </div>
                )}

                {step.key === "POST_MEASUREMENT" && (
                  <label className="ml-10 flex items-center gap-2 text-xs text-neutral-700">
                    <input
                      type="checkbox"
                      checked={cycle.nfProtocolPending}
                      onChange={(event) =>
                        void handleCycleUpdate({ nfProtocolPending: event.target.checked })
                      }
                      className="h-4 w-4 accent-brand"
                    />
                    Protocolo de NF com pendência
                  </label>
                )}
              </li>
            ))}
          </ol>
        </>
      )}
    </section>
  );
}
