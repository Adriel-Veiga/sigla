import { useState, type FormEvent } from "react";

import { createEmployee, deleteEmployee, updateEmployee } from "../api/client";
import type { ContractDetail, Employee, EmployeeUpdatePayload } from "../api/types";
import { toErrorMessage } from "../lib/errors";
import { Field, INPUT_CLASSES } from "./ui/Field";

interface TeamSectionProps {
  detail: ContractDetail;
  onChanged: () => Promise<void>;
}

export function TeamSection({ detail, onChanged }: TeamSectionProps) {
  const [name, setName] = useState("");
  const [role, setRole] = useState("");
  const [error, setError] = useState<string | null>(null);
  const [isAdding, setAdding] = useState(false);

  const handleAdd = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!name.trim()) {
      setError("Informe o nome do colaborador.");
      return;
    }

    setAdding(true);
    setError(null);
    try {
      await createEmployee(detail.id, { name: name.trim(), role: role.trim() || null });
      setName("");
      setRole("");
      await onChanged();
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível adicionar o colaborador."));
    } finally {
      setAdding(false);
    }
  };

  return (
    <section className="space-y-6">
      <header className="flex flex-wrap items-baseline gap-x-6 gap-y-2">
        <h2 className="text-lg font-medium">Equipe e conformidade</h2>
        <p className="text-sm text-neutral-600">
          Efetivo alocado: <strong>{detail.allocatedHeadcount}</strong> / previsto{" "}
          {detail.expectedHeadcount}
        </p>
        <p
          className={`text-sm ${
            detail.employeesWithPendingDocuments > 0 ? "text-amber-800" : "text-neutral-600"
          }`}
        >
          {detail.employeesWithPendingDocuments} com documentação incompleta
        </p>
      </header>

      <form
        onSubmit={handleAdd}
        className="grid gap-3 rounded-2xl bg-surface p-4 sm:grid-cols-[1fr_1fr_auto] sm:items-end"
      >
        <Field id="employeeName" label="Nome do colaborador">
          <input
            id="employeeName"
            value={name}
            onChange={(event) => setName(event.target.value)}
            maxLength={120}
            placeholder="Ex.: Maria Souza"
            className={INPUT_CLASSES}
          />
        </Field>
        <Field id="employeeRole" label="Função">
          <input
            id="employeeRole"
            value={role}
            onChange={(event) => setRole(event.target.value)}
            maxLength={120}
            placeholder="Ex.: Operadora"
            className={INPUT_CLASSES}
          />
        </Field>
        <button
          type="submit"
          disabled={isAdding}
          className="rounded-xl bg-brand px-5 py-3 text-sm font-medium text-white transition hover:bg-brand-dark disabled:cursor-not-allowed disabled:opacity-60"
        >
          {isAdding ? "Adicionando..." : "Adicionar"}
        </button>
      </form>

      {error && (
        <p role="alert" className="rounded-xl bg-status-red/10 px-4 py-3 text-sm text-red-800">
          {error}
        </p>
      )}

      {detail.employees.length === 0 ? (
        <p className="rounded-2xl border border-dashed border-neutral-300 px-5 py-6 text-sm text-neutral-600">
          Nenhum colaborador cadastrado para este contrato.
        </p>
      ) : (
        <ul className="divide-y divide-neutral-200 rounded-2xl border border-neutral-200">
          {detail.employees.map((employee) => (
            <EmployeeRow key={employee.id} employee={employee} onChanged={onChanged} />
          ))}
        </ul>
      )}
    </section>
  );
}

interface EmployeeRowProps {
  employee: Employee;
  onChanged: () => Promise<void>;
}

function EmployeeRow({ employee, onChanged }: EmployeeRowProps) {
  const [isSaving, setSaving] = useState(false);
  const [isEditing, setEditing] = useState(false);
  const [name, setName] = useState(employee.name);
  const [role, setRole] = useState(employee.role ?? "");
  const [error, setError] = useState<string | null>(null);

  const patch = async (changes: EmployeeUpdatePayload) => {
    setSaving(true);
    setError(null);
    try {
      await updateEmployee(employee.id, changes);
      await onChanged();
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível atualizar o colaborador."));
    } finally {
      setSaving(false);
    }
  };

  const handleDelete = async () => {
    if (!window.confirm(`Remover ${employee.name} da equipe?`)) {
      return;
    }

    setSaving(true);
    setError(null);
    try {
      await deleteEmployee(employee.id);
      await onChanged();
    } catch (cause) {
      setError(toErrorMessage(cause, "Não foi possível remover o colaborador."));
      setSaving(false);
    }
  };

  const handleEditSubmit = async (event: FormEvent<HTMLFormElement>) => {
    event.preventDefault();
    if (!name.trim()) {
      setError("Informe o nome do colaborador.");
      return;
    }
    await patch({ name: name.trim(), role: role.trim() || null });
    setEditing(false);
  };

  return (
    <li className={`flex flex-col gap-3 px-4 py-4 ${employee.isActive ? "" : "opacity-60"}`}>
      <div className="flex flex-wrap items-start justify-between gap-3">
        {isEditing ? (
          <form onSubmit={handleEditSubmit} className="flex flex-1 flex-wrap items-end gap-2">
            <div className="min-w-40 flex-1">
              <Field id={`employee-name-${employee.id}`} label="Nome">
                <input
                  id={`employee-name-${employee.id}`}
                  value={name}
                  onChange={(event) => setName(event.target.value)}
                  maxLength={120}
                  className={INPUT_CLASSES}
                />
              </Field>
            </div>
            <div className="min-w-40 flex-1">
              <Field id={`employee-role-${employee.id}`} label="Função">
                <input
                  id={`employee-role-${employee.id}`}
                  value={role}
                  onChange={(event) => setRole(event.target.value)}
                  maxLength={120}
                  className={INPUT_CLASSES}
                />
              </Field>
            </div>
            <button
              type="submit"
              disabled={isSaving}
              className="rounded-lg bg-brand px-4 py-3 text-xs font-medium text-white disabled:opacity-60"
            >
              Salvar
            </button>
            <button
              type="button"
              onClick={() => {
                setEditing(false);
                setName(employee.name);
                setRole(employee.role ?? "");
              }}
              className="rounded-lg px-3 py-3 text-xs font-medium text-neutral-600 hover:bg-neutral-100"
            >
              Cancelar
            </button>
          </form>
        ) : (
          <>
            <div>
              <p className="text-sm font-medium">{employee.name}</p>
              <p className="text-xs text-neutral-500">
                {employee.role ?? "Função não informada"}
                {!employee.isActive && " · inativo"}
              </p>
            </div>
            <div className="flex items-center gap-1 text-xs">
              <button
                type="button"
                onClick={() => setEditing(true)}
                className="rounded-lg px-2 py-1 text-neutral-600 hover:bg-neutral-100"
              >
                Editar
              </button>
              <button
                type="button"
                onClick={() => void patch({ isActive: !employee.isActive })}
                disabled={isSaving}
                className="rounded-lg px-2 py-1 text-neutral-600 hover:bg-neutral-100 disabled:opacity-50"
              >
                {employee.isActive ? "Desativar" : "Reativar"}
              </button>
              <button
                type="button"
                onClick={() => void handleDelete()}
                disabled={isSaving}
                className="rounded-lg px-2 py-1 text-red-700 hover:bg-red-50 disabled:opacity-50"
              >
                Remover
              </button>
            </div>
          </>
        )}
      </div>

      <div className="flex flex-wrap gap-5">
        <label className="flex items-center gap-2 text-xs text-neutral-700">
          <input
            type="checkbox"
            checked={employee.integrationDone}
            onChange={() => void patch({ integrationDone: !employee.integrationDone })}
            disabled={isSaving}
            className="h-4 w-4 accent-brand"
          />
          Integração
        </label>
        <label className="flex items-center gap-2 text-xs text-neutral-700">
          <input
            type="checkbox"
            checked={employee.asoDone}
            onChange={() => void patch({ asoDone: !employee.asoDone })}
            disabled={isSaving}
            className="h-4 w-4 accent-brand"
          />
          ASO
        </label>
        <label className="flex items-center gap-2 text-xs text-neutral-700">
          <input
            type="checkbox"
            checked={employee.badgeIssued}
            onChange={() => void patch({ badgeIssued: !employee.badgeIssued })}
            disabled={isSaving}
            className="h-4 w-4 accent-brand"
          />
          Crachá
        </label>
      </div>

      {error && (
        <p role="alert" className="text-xs text-red-700">
          {error}
        </p>
      )}
    </li>
  );
}
