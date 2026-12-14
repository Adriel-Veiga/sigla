import type { ContractHealth } from "../api/types";

interface HealthPanelProps {
  health: ContractHealth;
}

export function HealthPanel({ health }: HealthPanelProps) {
  if (health.reasons.length === 0) {
    return (
      <p className="rounded-xl bg-status-green/10 px-4 py-3 text-sm text-emerald-900">
        Todas as obrigações do período estão em dia.
      </p>
    );
  }

  return (
    <ul aria-label="Pendências do contrato" className="space-y-2">
      {health.reasons.map((reason) => (
        <li
          key={reason.code}
          className={`flex items-start gap-2 rounded-xl px-4 py-2 text-sm ${
            reason.severity === "BLOCKING"
              ? "bg-status-red/10 text-red-900"
              : "bg-status-yellow/15 text-amber-900"
          }`}
        >
          <span
            aria-hidden="true"
            className={`mt-1.5 h-2 w-2 shrink-0 rounded-full ${
              reason.severity === "BLOCKING" ? "bg-status-red" : "bg-status-yellow"
            }`}
          />
          {reason.message}
        </li>
      ))}
    </ul>
  );
}
