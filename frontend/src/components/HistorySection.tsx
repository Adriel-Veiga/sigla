import type { ContractDetail, ContractHistoryItem } from "../api/types";
import { formatCompetence, formatDate } from "../lib/format";
import { contractPath } from "../lib/router";
import { StatusPill } from "./StatusPill";

interface HistorySectionProps {
  detail: ContractDetail;
}

function pendingLabels(item: ContractHistoryItem): string[] {
  const labels: string[] = [];
  if (item.nfProtocolPending) {
    labels.push("NF com pendência");
  }
  if (!item.performanceFormDone) {
    labels.push("Desempenho pendente");
  }
  if (item.smsComplianceOk === false) {
    labels.push("SMS pendente");
  }
  return labels;
}

export function HistorySection({ detail }: HistorySectionProps) {
  const items = detail.history;
  const closed = items.filter((item) => item.stepsCompleted === item.stepsTotal).length;

  return (
    <section className="space-y-6">
      <header className="flex flex-wrap items-baseline gap-x-6 gap-y-2">
        <h2 className="text-lg font-medium">Histórico de competências</h2>
        <p className="text-sm text-neutral-600">
          {items.length} competência(s) no contrato · {closed} com a esteira concluída
        </p>
      </header>

      <ol className="space-y-3">
        {items.map((item) => {
          const isCurrent = item.competence === detail.competence;
          const progress = item.stepsTotal > 0 ? (item.stepsCompleted / item.stepsTotal) * 100 : 0;
          const pending = pendingLabels(item);

          return (
            <li
              key={item.competence}
              className={`rounded-2xl px-5 py-4 ${
                isCurrent ? "bg-white ring-1 ring-brand/30" : "bg-surface"
              }`}
            >
              <div className="flex flex-wrap items-start justify-between gap-3">
                <div>
                  <p className="flex items-center gap-2 text-sm font-medium">
                    {formatCompetence(item.competence)}
                    {isCurrent && (
                      <span className="rounded-full bg-brand/10 px-2 py-0.5 text-[11px] font-medium text-brand">
                        atual
                      </span>
                    )}
                  </p>
                  <p className="mt-0.5 text-xs text-neutral-600">
                    Prazo {formatDate(item.dueDate)} · {item.stepsCompleted}/{item.stepsTotal}{" "}
                    etapas
                  </p>
                </div>

                <div className="flex items-center gap-3">
                  <StatusPill level={item.health.level} reasons={item.health.reasons} />
                  <a
                    href={contractPath(detail.id, {
                      competence: item.competence,
                      tab: "medicao",
                    })}
                    className="text-xs font-medium text-brand hover:underline"
                  >
                    Abrir medição
                  </a>
                </div>
              </div>

              <div className="mt-3 flex flex-wrap items-center gap-4">
                <div className="h-1.5 w-40 overflow-hidden rounded-full bg-neutral-200">
                  <div className="h-full rounded-full bg-brand" style={{ width: `${progress}%` }} />
                </div>
                {pending.length === 0 ? (
                  <span className="text-xs text-neutral-500">Sem pendências registradas</span>
                ) : (
                  <ul className="flex flex-wrap gap-2">
                    {pending.map((label) => (
                      <li
                        key={label}
                        className="rounded-full bg-status-yellow/15 px-2 py-0.5 text-[11px] text-amber-900"
                      >
                        {label}
                      </li>
                    ))}
                  </ul>
                )}
              </div>
            </li>
          );
        })}
      </ol>
    </section>
  );
}
