import type { Contract, ContractCreatePayload } from "./types";

const API_BASE = import.meta.env.VITE_API_BASE_URL ?? "/api/v1";

export class ApiError extends Error {
  readonly status: number;

  constructor(message: string, status: number) {
    super(message);
    this.name = "ApiError";
    this.status = status;
  }
}

async function extractDetail(response: Response): Promise<string> {
  try {
    const body: unknown = await response.json();
    if (typeof body === "object" && body !== null && "detail" in body) {
      const detail = (body as { detail: unknown }).detail;
      if (typeof detail === "string") {
        return detail;
      }
      if (Array.isArray(detail) && detail.length > 0) {
        const first = detail[0] as { msg?: unknown };
        if (typeof first.msg === "string") {
          return first.msg;
        }
      }
    }
  } catch {
    // Resposta sem JSON (ex.: erro de proxy): usa a mensagem genérica abaixo.
  }
  return "Não foi possível concluir a operação.";
}

async function request<T>(path: string, init?: RequestInit): Promise<T> {
  let response: Response;
  try {
    response = await fetch(`${API_BASE}${path}`, {
      ...init,
      headers: { "Content-Type": "application/json", ...init?.headers },
    });
  } catch {
    throw new ApiError("Não foi possível conectar ao servidor.", 0);
  }

  if (!response.ok) {
    throw new ApiError(await extractDetail(response), response.status);
  }

  return (await response.json()) as T;
}

export function fetchContracts(competence?: string): Promise<Contract[]> {
  const query = competence ? `?competence=${encodeURIComponent(competence)}` : "";
  return request<Contract[]>(`/contracts${query}`);
}

export function createContract(payload: ContractCreatePayload): Promise<Contract> {
  return request<Contract>("/contracts", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}
