import { useCallback, useEffect, useRef, useState } from "react";

import { fetchContract } from "../api/client";
import type { ContractDetail } from "../api/types";

type LoadStatus = "loading" | "ready" | "error";

export function useContractDetail(contractId: number, competence: string | null) {
  const [detail, setDetail] = useState<ContractDetail | null>(null);
  const [status, setStatus] = useState<LoadStatus>("loading");
  const [error, setError] = useState<string | null>(null);
  const latestRequest = useRef(0);

  const reload = useCallback(async () => {
    const requestId = latestRequest.current + 1;
    latestRequest.current = requestId;
    setStatus("loading");
    setError(null);

    try {
      const result = await fetchContract(contractId, competence ?? undefined);
      if (latestRequest.current !== requestId) {
        return;
      }
      setDetail(result);
      setStatus("ready");
    } catch (cause) {
      if (latestRequest.current !== requestId) {
        return;
      }
      setError(cause instanceof Error ? cause.message : "Erro inesperado ao carregar o contrato.");
      setStatus("error");
    }
  }, [contractId, competence]);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { detail, status, error, reload };
}
