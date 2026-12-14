import { useCallback, useEffect, useRef, useState } from "react";

import { fetchContracts } from "../api/client";
import type { Contract } from "../api/types";

type LoadStatus = "loading" | "ready" | "error";

export function useContracts() {
  const [contracts, setContracts] = useState<Contract[]>([]);
  const [status, setStatus] = useState<LoadStatus>("loading");
  const [error, setError] = useState<string | null>(null);
  const latestRequest = useRef(0);

  const reload = useCallback(async () => {
    const requestId = latestRequest.current + 1;
    latestRequest.current = requestId;
    setStatus("loading");
    setError(null);

    try {
      const result = await fetchContracts();
      if (latestRequest.current !== requestId) {
        return;
      }
      setContracts(result);
      setStatus("ready");
    } catch (cause) {
      if (latestRequest.current !== requestId) {
        return;
      }
      setError(
        cause instanceof Error ? cause.message : "Erro inesperado ao carregar os contratos.",
      );
      setStatus("error");
    }
  }, []);

  useEffect(() => {
    void reload();
  }, [reload]);

  return { contracts, status, error, reload };
}
