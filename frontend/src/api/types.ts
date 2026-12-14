export type HealthLevel = "GREEN" | "YELLOW" | "RED";

export type Severity = "WARNING" | "BLOCKING";

export interface HealthReason {
  code: string;
  severity: Severity;
  message: string;
}

export interface ContractHealth {
  level: HealthLevel;
  reasons: HealthReason[];
}

export interface Contract {
  id: number;
  sapNumber: string;
  object: string;
  globalValueCents: number;
  currency: string;
  managerName: string;
  smsRequired: boolean;
  expectedHeadcount: number;
  allocatedHeadcount: number;
  employeesWithPendingDocuments: number;
  isActive: boolean;
  competence: string;
  stepsCompleted: number;
  stepsTotal: number;
  health: ContractHealth;
  createdAt: string;
}

export interface ContractCreatePayload {
  sapNumber: string;
  object: string;
  globalValueCents: number;
  managerName: string;
}
