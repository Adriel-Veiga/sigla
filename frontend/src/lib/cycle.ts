import type { StepStatus } from "../api/types";

export const STEP_STATUS_OPTIONS: Array<{ value: StepStatus; label: string }> = [
  { value: "PENDING", label: "Pendente" },
  { value: "IN_PROGRESS", label: "Em andamento" },
  { value: "DONE", label: "Concluída" },
];
