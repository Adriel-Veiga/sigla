import type { Contract, User } from "../api/types";
import { contractPath } from "../lib/router";

interface ContractSidebarProps {
  contracts: Contract[];
  isLoading: boolean;
  activeContractId: number | null;
  user: User;
  onLogout: () => Promise<void>;
}

const SKELETON_ITEMS = 5;

const ROLE_LABELS: Record<User["role"], string> = {
  ADMIN: "Administrador",
  FISCAL: "Fiscal de contrato",
};

export function ContractSidebar({
  contracts,
  isLoading,
  activeContractId,
  user,
  onLogout,
}: ContractSidebarProps) {
  return (
    <aside className="w-full shrink-0 bg-sidebar px-5 py-8 sm:px-8 md:min-h-screen md:w-[320px] md:py-10 lg:w-[340px]">
      <div className="flex min-h-full flex-col md:sticky md:top-10 md:min-h-0">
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

        <div className="mt-8 border-t border-neutral-400/30 pt-4">
          <p className="text-sm font-medium text-neutral-800">{user.name}</p>
          <p className="text-xs text-neutral-600">{ROLE_LABELS[user.role]}</p>
          <button
            type="button"
            onClick={() => void onLogout()}
            className="mt-2 text-xs font-medium text-neutral-600 transition hover:text-brand"
          >
            Sair
          </button>
        </div>
      </div>
    </aside>
  );
}
