export interface User {
  id: number;
  name: string;
  email: string;
}

export interface SetupStatus {
  needsSetup: boolean;
}

export interface RegisterPayload {
  name: string;
  email: string;
  password: string;
}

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
  currency?: string;
  managerName: string;
}

export interface ContractUpdatePayload {
  sapNumber?: string;
  object?: string;
  globalValueCents?: number;
  currency?: string;
  managerName?: string;
  adminInspector?: string | null;
  technicalInspector?: string | null;
  contractorName?: string | null;
  prepostoName?: string | null;
  prepostoEmail?: string | null;
  prepostoPhone?: string | null;
  smsRequired?: boolean;
  expectedHeadcount?: number;
  isActive?: boolean;
}

export interface Employee {
  id: number;
  name: string;
  role: string | null;
  integrationDone: boolean;
  asoDone: boolean;
  badgeIssued: boolean;
  isActive: boolean;
  documentsComplete: boolean;
}

export interface EmployeeCreatePayload {
  name: string;
  role?: string | null;
  integrationDone?: boolean;
  asoDone?: boolean;
  badgeIssued?: boolean;
}

export interface EmployeeUpdatePayload {
  name?: string;
  role?: string | null;
  integrationDone?: boolean;
  asoDone?: boolean;
  badgeIssued?: boolean;
  isActive?: boolean;
}

export type StepStatus = "PENDING" | "IN_PROGRESS" | "DONE";

export interface CycleStep {
  key: string;
  label: string;
  position: number;
  status: StepStatus;
  completedAt: string | null;
  note: string | null;
}

export interface Cycle {
  id: number;
  competence: string;
  dueDate: string;
  nfProtocolPending: boolean;
  performanceFormDone: boolean;
  smsComplianceOk: boolean | null;
  steps: CycleStep[];
}

export interface CycleCreatePayload {
  competence?: string;
}

export interface CycleUpdatePayload {
  dueDate?: string;
  nfProtocolPending?: boolean;
  performanceFormDone?: boolean;
  smsComplianceOk?: boolean | null;
}

export interface CycleStepUpdatePayload {
  status: StepStatus;
  note?: string | null;
}

export interface ContractHistoryItem {
  competence: string;
  dueDate: string;
  stepsCompleted: number;
  stepsTotal: number;
  nfProtocolPending: boolean;
  performanceFormDone: boolean;
  smsComplianceOk: boolean | null;
  health: ContractHealth;
}

export interface ContractDetail extends Contract {
  adminInspector: string | null;
  technicalInspector: string | null;
  contractorName: string | null;
  prepostoName: string | null;
  prepostoEmail: string | null;
  prepostoPhone: string | null;
  competences: string[];
  cycle: Cycle | null;
  employees: Employee[];
  history: ContractHistoryItem[];
}
