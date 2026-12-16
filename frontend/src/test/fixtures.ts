import type {
  ContractDetail,
  ContractHistoryItem,
  Cycle,
  CycleStep,
  CycleSubstep,
  Employee,
} from "../api/types";

const STEP_LABELS = ["RO", "Relatório consolidado", "Medição", "Aprovação de NL e pagamento"];

const STEP_KEYS = ["RO", "REPORT", "MEASUREMENT", "POST_MEASUREMENT"];

const SUBSTEPS: Record<string, Array<{ key: string; label: string }>> = {
  MEASUREMENT: [
    { key: "PEDIDO", label: "Pedido" },
    { key: "FRS", label: "FRS" },
    { key: "RM", label: "RM" },
    { key: "NL", label: "NL" },
  ],
  POST_MEASUREMENT: [
    { key: "NL_APPROVAL", label: "Aprovação de NL pelo gerente" },
    { key: "PAYMENT_RELEASE", label: "Liberação de pagamento para os funcionários" },
    { key: "SUPPLIER_DOCUMENTS", label: "Envio de documento para os fornecedores" },
  ],
};

function buildSubsteps(stepKey: string): CycleSubstep[] {
  return (SUBSTEPS[stepKey] ?? []).map((substep, position) => ({
    ...substep,
    position,
    status: "PENDING" as const,
    completedAt: null,
  }));
}

export function buildSteps(): CycleStep[] {
  return STEP_KEYS.map((key, position) => ({
    key,
    label: STEP_LABELS[position] ?? key,
    position,
    status: "PENDING" as const,
    completedAt: null,
    note: null,
    substeps: buildSubsteps(key),
  }));
}

export function buildCycle(overrides: Partial<Cycle> = {}): Cycle {
  return {
    id: 10,
    competence: "2026-12",
    dueDate: "2027-01-10",
    nfProtocolPending: false,
    performanceFormDone: false,
    smsComplianceOk: null,
    steps: buildSteps(),
    ...overrides,
  };
}

export function buildEmployee(overrides: Partial<Employee> = {}): Employee {
  return {
    id: 100,
    name: "Maria Souza",
    role: "Operadora",
    integrationDone: true,
    asoDone: false,
    badgeIssued: false,
    isActive: true,
    documentsComplete: false,
    ...overrides,
  };
}

export function buildHistoryItem(
  overrides: Partial<ContractHistoryItem> = {},
): ContractHistoryItem {
  return {
    competence: "2026-11",
    dueDate: "2026-12-10",
    stepsCompleted: 4,
    stepsTotal: 4,
    nfProtocolPending: false,
    performanceFormDone: true,
    smsComplianceOk: null,
    health: { level: "GREEN", reasons: [] },
    ...overrides,
  };
}

export function buildContractDetail(overrides: Partial<ContractDetail> = {}): ContractDetail {
  return {
    id: 1,
    sapNumber: "SAP-4500123456",
    object: "Contrato de teste",
    globalValueCents: 12_500_000,
    currency: "BRL",
    managerName: "Ana Paula Ribeiro",
    smsRequired: false,
    expectedHeadcount: 2,
    allocatedHeadcount: 1,
    employeesWithPendingDocuments: 1,
    isActive: true,
    competence: "2026-12",
    stepsCompleted: 0,
    stepsTotal: 4,
    health: { level: "YELLOW", reasons: [] },
    createdAt: "2026-12-01T12:00:00Z",
    adminInspector: null,
    technicalInspectors: [],
    backupInspector: null,
    prepostoName: null,
    prepostoEmail: null,
    prepostoPhone: null,
    competences: ["2026-12"],
    cycle: buildCycle(),
    employees: [buildEmployee()],
    history: [
      buildHistoryItem({
        competence: "2026-12",
        stepsCompleted: 0,
        health: { level: "YELLOW", reasons: [] },
      }),
      buildHistoryItem(),
    ],
    ...overrides,
  };
}
