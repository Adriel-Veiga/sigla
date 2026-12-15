import { updateContract } from "../api/client";
import type { ContractUpdatePayload } from "../api/types";
import { useContractDetail } from "../hooks/useContractDetail";
import { formatCompetence, formatCurrency } from "../lib/format";
import { contractPath, type ContractTab } from "../lib/router";
import { ContractDetailsForm } from "./ContractDetailsForm";
import { CycleSection } from "./CycleSection";
import { HealthPanel } from "./HealthPanel";
import { HistorySection } from "./HistorySection";
import { StatusPill } from "./StatusPill";
import { TeamSection } from "./TeamSection";

const TAB_LABELS: Record<ContractTab, string> = {
  dados: "Dados cadastrais",
  equipe: "Equipe",
  medicao: "Medição",
  historico: "Histórico",
};

interface ContractDetailPageProps {
  contractId: number;
  competence: string | null;
  tab: ContractTab;
}

export function ContractDetailPage({ contractId, competence, tab }: ContractDetailPageProps) {
  const { detail, status, error, reload } = useContractDetail(contractId, competence);

  if (status === "loading" && !detail) {
    return (
      <div aria-label="Carregando contrato" className="space-y-4">
        <div className="h-4 w-36 animate-pulse rounded bg-neutral-200" />
        <div className="h-10 w-2/3 animate-pulse rounded bg-neutral-200" />
        <div className="h-24 animate-pulse rounded-2xl bg-neutral-100" />
        <div className="h-64 animate-pulse rounded-2xl bg-neutral-100" />
      </div>
    );
  }

  if (error && !detail) {
    return (
      <div
        role="alert"
        className="flex flex-wrap items-center justify-between gap-3 rounded-xl border border-status-red/40 bg-status-red/10 px-4 py-3 text-sm text-red-900"
      >
        <span>{error}</span>
        <button
          type="button"
          onClick={() => void reload()}
          className="rounded-lg bg-white/70 px-3 py-1.5 text-xs font-medium text-red-900 hover:bg-white"
        >
          Tentar novamente
        </button>
      </div>
    );
  }

  if (!detail) {
    return null;
  }

  const handleSave = async (payload: ContractUpdatePayload) => {
    await updateContract(contractId, payload, detail.competence);
    await reload();
  };

  return (
    <div className="space-y-6">
      <a href="#/" className="text-xs font-medium text-neutral-500 hover:text-brand">
        ← Voltar para o painel
      </a>

      <header className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <p className="text-xs font-medium uppercase tracking-wider text-neutral-500">
            SAP {detail.sapNumber} · {formatCompetence(detail.competence)} ·{" "}
            {formatCurrency(detail.globalValueCents, detail.currency)}
          </p>
          <h1 className="mt-1 text-2xl font-light tracking-wide sm:text-3xl">{detail.object}</h1>
          <p className="mt-1 text-sm text-neutral-500">
            Gerente: {detail.managerName}
            {detail.allocatedHeadcount > 0 &&
              ` · Efetivo ${detail.allocatedHeadcount}/${detail.expectedHeadcount}`}
          </p>
        </div>
        <StatusPill level={detail.health.level} reasons={detail.health.reasons} />
      </header>

      {error && (
        <p role="alert" className="rounded-xl bg-status-red/10 px-4 py-3 text-sm text-red-800">
          {error}
        </p>
      )}

      <HealthPanel health={detail.health} />

      <nav aria-label="Seções do contrato" className="flex flex-wrap gap-1 border-b border-neutral-200">
        {(Object.keys(TAB_LABELS) as ContractTab[]).map((item) => {
          const isActive = item === tab;
          return (
            <a
              key={item}
              href={contractPath(detail.id, { competence: detail.competence, tab: item })}
              aria-current={isActive ? "page" : undefined}
              className={`-mb-px border-b-2 px-4 py-2 text-sm transition ${
                isActive
                  ? "border-brand font-medium text-brand"
                  : "border-transparent text-neutral-600 hover:text-neutral-900"
              }`}
            >
              {TAB_LABELS[item]}
            </a>
          );
        })}
      </nav>

      {tab === "dados" && (
        <ContractDetailsForm key={detail.id} detail={detail} onSave={handleSave} />
      )}
      {tab === "equipe" && <TeamSection detail={detail} onChanged={reload} />}
      {tab === "medicao" && <CycleSection detail={detail} onChanged={reload} />}
      {tab === "historico" && <HistorySection detail={detail} />}
    </div>
  );
}
