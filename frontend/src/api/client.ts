import type {
  Contract,
  ContractCreatePayload,
  ContractDetail,
  ContractUpdatePayload,
  Cycle,
  CycleCreatePayload,
  CycleStepUpdatePayload,
  CycleUpdatePayload,
  Employee,
  EmployeeCreatePayload,
  EmployeeUpdatePayload,
  RegisterPayload,
  SetupStatus,
  User,
} from "./types";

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
    if (response.status === 401 && !path.startsWith("/auth/")) {
      window.dispatchEvent(new Event("sigla:unauthorized"));
    }
    throw new ApiError(await extractDetail(response), response.status);
  }

  if (response.status === 204) {
    return undefined as T;
  }

  return (await response.json()) as T;
}

export function fetchContracts(competence?: string): Promise<Contract[]> {
  const query = competence ? `?competence=${encodeURIComponent(competence)}` : "";
  return request<Contract[]>(`/contracts${query}`);
}

export function fetchSetupStatus(): Promise<SetupStatus> {
  return request<SetupStatus>("/auth/setup");
}

export function register(payload: RegisterPayload): Promise<User> {
  return request<User>("/auth/register", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function login(email: string, password: string): Promise<User> {
  return request<User>("/auth/login", {
    method: "POST",
    body: JSON.stringify({ email, password }),
  });
}

export function logout(): Promise<void> {
  return request<void>("/auth/logout", { method: "POST" });
}

export function fetchMe(): Promise<User> {
  return request<User>("/auth/me");
}

export function createContract(payload: ContractCreatePayload): Promise<Contract> {
  return request<Contract>("/contracts", {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function fetchContract(contractId: number, competence?: string): Promise<ContractDetail> {
  const query = competence ? `?competence=${encodeURIComponent(competence)}` : "";
  return request<ContractDetail>(`/contracts/${contractId}${query}`);
}

export function updateContract(
  contractId: number,
  payload: ContractUpdatePayload,
  competence?: string,
): Promise<ContractDetail> {
  const query = competence ? `?competence=${encodeURIComponent(competence)}` : "";
  return request<ContractDetail>(`/contracts/${contractId}${query}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function createEmployee(
  contractId: number,
  payload: EmployeeCreatePayload,
): Promise<Employee> {
  return request<Employee>(`/contracts/${contractId}/employees`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateEmployee(
  employeeId: number,
  payload: EmployeeUpdatePayload,
): Promise<Employee> {
  return request<Employee>(`/employees/${employeeId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function deleteEmployee(employeeId: number): Promise<void> {
  return request<void>(`/employees/${employeeId}`, { method: "DELETE" });
}

export function createCycle(
  contractId: number,
  payload: CycleCreatePayload,
): Promise<Cycle> {
  return request<Cycle>(`/contracts/${contractId}/cycles`, {
    method: "POST",
    body: JSON.stringify(payload),
  });
}

export function updateCycle(cycleId: number, payload: CycleUpdatePayload): Promise<Cycle> {
  return request<Cycle>(`/cycles/${cycleId}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}

export function updateCycleStep(
  cycleId: number,
  stepKey: string,
  payload: CycleStepUpdatePayload,
): Promise<Cycle> {
  return request<Cycle>(`/cycles/${cycleId}/steps/${encodeURIComponent(stepKey)}`, {
    method: "PATCH",
    body: JSON.stringify(payload),
  });
}
