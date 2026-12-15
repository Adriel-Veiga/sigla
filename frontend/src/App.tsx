import { useState } from "react";

import { createContract } from "./api/client";
import type { ContractCreatePayload } from "./api/types";
import { ContractDetailPage } from "./components/ContractDetailPage";
import { ContractSidebar } from "./components/ContractSidebar";
import { Dashboard } from "./components/Dashboard";
import { NewContractDialog } from "./components/NewContractDialog";
import { useContracts } from "./hooks/useContracts";
import { useRoute } from "./lib/router";

export default function App() {
  const route = useRoute();
  const { contracts, status, error, reload } = useContracts();
  const [isDialogOpen, setDialogOpen] = useState(false);

  const handleCreate = async (payload: ContractCreatePayload) => {
    await createContract(payload);
    setDialogOpen(false);
    await reload();
  };

  return (
    <div className="flex min-h-screen flex-col md:flex-row">
      <ContractSidebar
        contracts={contracts}
        isLoading={status === "loading"}
        activeContractId={route.name === "contract" ? route.contractId : null}
      />

      <main className="flex-1 px-5 py-8 pb-28 sm:px-8 md:px-10 lg:px-14 lg:py-10">
        {route.name === "contract" ? (
          <ContractDetailPage
            contractId={route.contractId}
            competence={route.competence}
            tab={route.tab}
          />
        ) : (
          <Dashboard
            contracts={contracts}
            isLoading={status === "loading"}
            error={error}
            onRetry={reload}
            onCreateClick={() => setDialogOpen(true)}
          />
        )}
      </main>

      {route.name !== "contract" && (
        <button
          type="button"
          onClick={() => setDialogOpen(true)}
          aria-label="Adicionar novo contrato"
          className="fixed bottom-6 right-6 z-40 flex h-16 w-16 items-center justify-center rounded-full bg-brand text-3xl font-light text-white shadow-lg transition hover:bg-brand-dark focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
        >
          +
        </button>
      )}

      <NewContractDialog
        open={isDialogOpen}
        onClose={() => setDialogOpen(false)}
        onCreate={handleCreate}
      />
    </div>
  );
}
