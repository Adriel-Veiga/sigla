import type { ReactNode } from "react";

export const INPUT_CLASSES =
  "w-full rounded-xl border border-transparent bg-neutral-200/80 px-4 py-3 text-sm outline-none transition focus:border-brand focus:bg-white";

export const LABEL_CLASSES = "mb-1.5 block text-sm font-medium text-neutral-700";

interface FieldProps {
  id: string;
  label: string;
  error?: string;
  children: ReactNode;
}

export function Field({ id, label, error, children }: FieldProps) {
  return (
    <div>
      <label htmlFor={id} className={LABEL_CLASSES}>
        {label}
      </label>
      {children}
      {error && (
        <p id={`${id}-error`} role="alert" className="mt-1 text-xs text-red-700">
          {error}
        </p>
      )}
    </div>
  );
}
