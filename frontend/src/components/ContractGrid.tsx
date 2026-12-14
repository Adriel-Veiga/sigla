import type { Contract } from "../api/types";
import { ContractCard } from "./ContractCard";

interface ContractGridProps {
  contracts: Contract[];
  isLoading: boolean;
  hasError: boolean;
  onCreateClick: () => void;
}

const SKELETON_ITEMS = 6;

export function ContractGrid({ contracts, isLoading, hasError, onCreateClick }: ContractGridProps) {
  if (isLoading) {
    return (
      <div className="grid gap-5 sm:grid-cols-2" aria-label="Carregando contratos">
        {Array.from({ length: SKELETON_ITEMS }, (_, index) => (
          <div key={index} className="min-h-44 animate-pulse rounded-2xl bg-card/70" />
        ))}
      </div>
    );
  }

  if (contracts.length === 0) {
    if (hasError) {
      return null;
    }
    return (
      <div className="flex flex-col items-start gap-4 rounded-2xl border border-dashed border-neutral-300 px-6 py-10">
        <div>
          <p className="text-base font-medium text-neutral-800">
            Nenhum contrato cadastrado ainda
          </p>
          <p className="mt-1 text-sm text-neutral-600">
            Use o botão + para adicionar o primeiro contrato da sua carteira.
          </p>
        </div>
        <button
          type="button"
          onClick={onCreateClick}
          className="rounded-xl bg-brand px-4 py-2 text-sm font-medium text-white transition hover:bg-brand-dark"
        >
          Cadastrar contrato
        </button>
      </div>
    );
  }

  return (
    <div className="grid gap-5 sm:grid-cols-2">
      {contracts.map((contract) => (
        <ContractCard key={contract.id} contract={contract} />
      ))}
    </div>
  );
}
