import type { Contract } from "../api/types";
import { ContractGrid } from "./ContractGrid";

interface DashboardProps {
  contracts: Contract[];
  isLoading: boolean;
  error: string | null;
  onRetry: () => Promise<void> | void;
  onCreateClick: () => void;
}

export function Dashboard({ contracts, isLoading, error, onRetry, onCreateClick }: DashboardProps) {
  return (
    <>
      <header className="mb-8">
        <h1 className="text-2xl font-light tracking-[0.08em] sm:text-3xl">
          STATUS DOS CONTRATOS
        </h1>
        <p className="mt-2 text-sm text-neutral-500">
          {contracts.length > 0
            ? `${contracts.length} contrato(s) ativo(s) na sua carteira`
            : "Sua carteira de contratos"}
        </p>
      </header>

      {error && (
        <div
          role="alert"
          className="mb-6 flex flex-wrap items-center justify-between gap-3 rounded-xl border border-status-red/40 bg-status-red/10 px-4 py-3 text-sm text-red-900"
        >
          <span>{error}</span>
          <button
            type="button"
            onClick={() => void onRetry()}
            className="rounded-lg bg-white/70 px-3 py-1.5 text-xs font-medium text-red-900 hover:bg-white"
          >
            Tentar novamente
          </button>
        </div>
      )}

      <ContractGrid
        contracts={contracts}
        isLoading={isLoading}
        hasError={Boolean(error)}
        onCreateClick={onCreateClick}
      />
    </>
  );
}
