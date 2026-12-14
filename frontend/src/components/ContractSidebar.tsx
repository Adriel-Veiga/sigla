import type { Contract } from "../api/types";
import { contractPath } from "../lib/router";

interface ContractSidebarProps {
  contracts: Contract[];
  isLoading: boolean;
  activeContractId: number | null;
}

const SKELETON_ITEMS = 5;

export function ContractSidebar({ contracts, isLoading, activeContractId }: ContractSidebarProps) {
  return (
    <aside className="w-full shrink-0 bg-sidebar px-5 py-8 sm:px-8 md:min-h-screen md:w-[320px] md:py-10 lg:w-[340px]">
      <div className="md:sticky md:top-10">
        <a href="#/" className="block">
          <h2 className="text-xl font-light tracking-[0.08em] sm:text-2xl">SEUS CONTRATOS</h2>
        </a>

        <nav aria-label="Seus contratos" className="mt-6 flex flex-col gap-3">
          {isLoading &&
            Array.from({ length: SKELETON_ITEMS }, (_, index) => (
              <div key={index} className="h-14 animate-pulse rounded-xl bg-white/40" />
            ))}

          {!isLoading && contracts.length === 0 && (
            <p className="text-sm text-neutral-600">Nenhum contrato cadastrado ainda.</p>
          )}

          {contracts.map((contract) => {
            const isActive = contract.id === activeContractId;
            return (
              <a
                key={contract.id}
                href={contractPath(contract.id)}
                aria-current={isActive ? "page" : undefined}
                className={`block rounded-xl px-4 py-3 transition focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand ${
                  isActive ? "bg-white/80 ring-1 ring-brand/30" : "bg-white/45 hover:bg-white/70"
                }`}
              >
                <span className="block text-xs font-medium uppercase tracking-wide text-neutral-500">
                  SAP {contract.sapNumber}
                </span>
                <span className="mt-0.5 block truncate text-sm text-neutral-800">
                  {contract.object}
                </span>
              </a>
            );
          })}
        </nav>
      </div>
    </aside>
  );
}
