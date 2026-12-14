import type { Contract } from "../api/types";
import { contractPath } from "../lib/router";
import { formatCompetence, formatCurrency } from "../lib/format";
import { StatusPill } from "./StatusPill";

interface ContractCardProps {
  contract: Contract;
}

export function ContractCard({ contract }: ContractCardProps) {
  const mainReason = contract.health.reasons[0]?.message;
  const allReasons = contract.health.reasons.map((reason) => reason.message).join(" · ");

  return (
    <a
      href={contractPath(contract.id)}
      className="flex min-h-44 scroll-mt-6 flex-col justify-between rounded-2xl bg-card p-5 transition hover:bg-card/70 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-brand"
    >
      <div>
        <p className="text-xs font-medium uppercase tracking-wider text-neutral-500">
          SAP {contract.sapNumber}
        </p>
        <h3 className="mt-1 line-clamp-2 text-base font-medium text-neutral-900">
          {contract.object}
        </h3>
      </div>

      <div className="mt-4">
        <div className="flex items-end justify-between gap-3">
          <div>
            <p className="text-sm font-semibold">
              {formatCurrency(contract.globalValueCents, contract.currency)}
            </p>
            <p className="mt-0.5 text-xs text-neutral-600">
              {contract.stepsCompleted}/{contract.stepsTotal} etapas ·{" "}
              {formatCompetence(contract.competence)}
            </p>
            <p className="mt-0.5 text-xs text-neutral-600">
              Efetivo {contract.allocatedHeadcount}/{contract.expectedHeadcount}
            </p>
          </div>
          <StatusPill level={contract.health.level} reasons={contract.health.reasons} />
        </div>

        {mainReason && (
          <p className="mt-3 truncate text-xs text-neutral-600" title={allReasons}>
            {mainReason}
          </p>
        )}
      </div>
    </a>
  );
}
