import type { HealthLevel, HealthReason } from "../api/types";

const LEVELS: Record<HealthLevel, { label: string; dot: string; ring: string }> = {
  GREEN: { label: "Em dia", dot: "bg-status-green", ring: "ring-status-green/40" },
  YELLOW: { label: "Atenção", dot: "bg-status-yellow", ring: "ring-status-yellow/50" },
  RED: { label: "Crítico", dot: "bg-status-red", ring: "ring-status-red/40" },
};

interface StatusPillProps {
  level: HealthLevel;
  reasons?: HealthReason[];
}

export function StatusPill({ level, reasons = [] }: StatusPillProps) {
  const config = LEVELS[level];
  const tooltip =
    reasons.length > 0 ? reasons.map((reason) => reason.message).join(" · ") : "Sem pendências";

  return (
    <span
      title={tooltip}
      className={`inline-flex shrink-0 items-center gap-2 rounded-full bg-white/70 px-3 py-1 text-xs font-medium text-neutral-700 ring-1 ${config.ring}`}
    >
      <span aria-hidden="true" className={`h-2.5 w-2.5 rounded-full ${config.dot}`} />
      {config.label}
    </span>
  );
}
