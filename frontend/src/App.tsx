import { useEffect, useState } from "react";

import { createContract } from "./api/client";
import type { ContractCreatePayload, User } from "./api/types";
import { ContractDetailPage } from "./components/ContractDetailPage";
import { ContractSidebar } from "./components/ContractSidebar";
import { Dashboard } from "./components/Dashboard";
import { LoginPage } from "./components/LoginPage";
import { NewContractDialog } from "./components/NewContractDialog";
import { RegisterPage } from "./components/RegisterPage";
import { useAuth } from "./hooks/useAuth";
import { useContracts } from "./hooks/useContracts";
import { useRoute } from "./lib/router";

export default function App() {
  const { user, needsSetup, status, signIn, signUp, signOut } = useAuth();

  if (status === "loading") {
    return (
      <div className="flex min-h-screen items-center justify-center bg-sidebar text-sm text-neutral-600">
        Carregando...
      </div>
    );
  }

  if (!user) {
    return needsSetup ? <RegisterPage onRegister={signUp} /> : <LoginPage onLogin={signIn} />;
  }

  return <SignedInApp user={user} onLogout={signOut} />;
}

interface SignedInAppProps {
  user: User;
  onLogout: () => Promise<void>;
}

function SignedInApp({ user, onLogout }: SignedInAppProps) {
  const route = useRoute();
  const { contracts, status, error, reload } = useContracts();
  const [isDialogOpen, setDialogOpen] = useState(false);

  useEffect(() => {
    if (route.name === "login") {
      window.location.hash = "#/";
    }
  }, [route]);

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
        user={user}
        onLogout={onLogout}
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
