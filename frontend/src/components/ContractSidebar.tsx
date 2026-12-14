import type { Contract } from "../api/types";

interface ContractSidebarProps {
  contracts: Contract[];
  isLoading: boolean;
}

const SKELETON_ITEMS = 5;

export function ContractSidebar({ contracts, isLoading }: ContractSidebarProps) {
  return (
    <aside className="w-full shrink-0 bg-sidebar px-5 py-8 sm:px-8 md:min-h-screen md:w-[320px] md:py-10 lg:w-[340px]">
      <div className="md:sticky md:top-10">
        <h2 className="text-xl font-light tracking-[0.08em] sm:text-2xl">SEUS CONTRATOS</h2>

        <nav aria-label="Seus contratos" className="mt-6 flex flex-col gap-3">
          {isLoading &&
            Array.from({ length: SKELETON_ITEMS }, (_, index) => (
              <div key={index} className="h-14 animate-pulse rounded-xl bg-white/40" />
            ))}

          {!isLoading && contracts.length === 0 && (
            <p className="text-sm text-neutral-600">Nenhum contrato cadastrado ainda.</p>
          )}

          {contracts.map((contract) => (
            <a
              key={contract.id}
              href={`#contract-${contract.id}`}
              className="block rounded-xl bg-white/45 px-4 py-3 transition hover:bg-white/70 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
            >
              <span className="block text-xs font-medium uppercase tracking-wide text-neutral-500">
                SAP {contract.sapNumber}
              </span>
              <span className="mt-0.5 block truncate text-sm text-neutral-800">
                {contract.object}
              </span>
            </a>
          ))}
        </nav>
      </div>
    </aside>
  );
}
