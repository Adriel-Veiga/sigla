import { useState } from "react";

import { createContract } from "./api/client";
import type { ContractCreatePayload } from "./api/types";
import { ContractGrid } from "./components/ContractGrid";
import { ContractSidebar } from "./components/ContractSidebar";
import { NewContractDialog } from "./components/NewContractDialog";
import { useContracts } from "./hooks/useContracts";

export default function App() {
  const { contracts, status, error, reload } = useContracts();
  const [isDialogOpen, setDialogOpen] = useState(false);

  const handleCreate = async (payload: ContractCreatePayload) => {
    await createContract(payload);
    setDialogOpen(false);
    await reload();
  };

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <ContractSidebar contracts={contracts} isLoading={status === "loading"} />

      <main className="flex-1 px-5 py-8 sm:px-8 md:px-10 lg:px-14 lg:py-10">
        <header className="mb-8">
          <h1 className="text-2xl font-light tracking-[0.08em] sm:text-3xl">
            ESTADO DOS CONTRATOS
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
              onClick={() => void reload()}
              className="rounded-lg bg-white/70 px-3 py-1.5 text-xs font-medium text-red-900 hover:bg-white"
            >
              Tentar novamente
            </button>
          </div>
        )}

        <ContractGrid
          contracts={contracts}
          isLoading={status === "loading"}
          hasError={Boolean(error)}
          onCreateClick={() => setDialogOpen(true)}
        />
      </main>

      <button
        type="button"
        onClick={() => setDialogOpen(true)}
        aria-label="Adicionar novo contrato"
        className="fixed bottom-6 right-6 z-40 flex h-16 w-16 items-center justify-center rounded-full bg-brand text-3xl font-light text-white shadow-lg transition hover:bg-brand-dark focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
      >
        +
      </button>

      <NewContractDialog
        open={isDialogOpen}
        onClose={() => setDialogOpen(false)}
        onCreate={handleCreate}
      />
    </div>
  );
}
