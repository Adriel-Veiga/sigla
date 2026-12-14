import { useEffect, useRef, type MouseEvent } from "react";

import type { ContractCreatePayload } from "../api/types";
import { NewContractForm } from "./NewContractForm";

interface NewContractDialogProps {
  open: boolean;
  onClose: () => void;
  onCreate: (payload: ContractCreatePayload) => Promise<void>;
}

export function NewContractDialog({ open, onClose, onCreate }: NewContractDialogProps) {
  const dialogRef = useRef<HTMLDialogElement>(null);

  useEffect(() => {
    const dialog = dialogRef.current;
    if (!dialog) {
      return;
    }
    if (open && !dialog.open) {
      dialog.showModal();
    }
    if (!open && dialog.open) {
      dialog.close();
    }
  }, [open]);

  const handleBackdropClick = (event: MouseEvent<HTMLDialogElement>) => {
    if (event.target === event.currentTarget) {
      onClose();
    }
  };

  return (
    <dialog
      ref={dialogRef}
      onClose={onClose}
      onClick={handleBackdropClick}
      aria-labelledby="new-contract-title"
      className="m-auto w-[min(620px,calc(100vw-2rem))] rounded-3xl bg-surface p-6 shadow-2xl backdrop:bg-neutral-900/40 sm:p-10"
    >
      <h2 id="new-contract-title" className="text-2xl font-light tracking-wide">
        Novo Contrato
      </h2>
      <div className="mt-8">
        {open && <NewContractForm onCreate={onCreate} onCancel={onClose} />}
      </div>
    </dialog>
  );
}
