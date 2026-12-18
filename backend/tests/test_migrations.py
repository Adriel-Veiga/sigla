import json
import os
import sqlite3
import subprocess
import sys
from datetime import UTC, datetime
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]
LEGACY_REVISION = "7d6b900213ce"


def run_alembic(url: str, *args: str) -> None:
    result = subprocess.run(
        [sys.executable, "-m", "alembic", *args],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        env={**os.environ, "SIGLA_DATABASE_URL": url},
        check=False,
    )
    assert result.returncode == 0, result.stderr


def insert_legacy_contract(db_path: Path) -> None:
    now = datetime.now(UTC).isoformat()

    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "insert into contracts (sap_number, object, global_value_cents, currency,"
            " manager_name, admin_inspector, technical_inspector, contractor_name,"
            " sms_required, expected_headcount, is_active, created_at, updated_at)"
            " values (?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (
                "SAP-LEGADO",
                "Contrato legado",
                5_000_000_000,
                "BRL",
                "Gerente",
                "Fiscal Administrativo",
                "Fiscal Técnico Antigo",
                "Contratada Antiga",
                0,
                0,
                1,
                now,
                now,
            ),
        )
        contract_id = conn.execute("select id from contracts").fetchone()[0]
        conn.execute(
            "insert into cycles (contract_id, competence, due_date, nf_protocol_pending,"
            " performance_form_done, sms_compliance_ok, created_at) values (?,?,?,?,?,?,?)",
            (contract_id, "2026-12", "2027-01-10", 0, 1, None, now),
        )
        cycle_id = conn.execute("select id from cycles").fetchone()[0]

        for position, key in enumerate(
            ["RO", "REPORT", "APPROVAL", "MEASUREMENT", "FRS", "RM", "ANL"]
        ):
            status = "DONE" if position < 5 else "PENDING"
            conn.execute(
                "insert into cycle_steps (cycle_id, key, position, status, completed_at, note)"
                " values (?,?,?,?,?,?)",
                (cycle_id, key, position, status, now if status == "DONE" else None, None),
            )
        conn.commit()


def test_upgrade_backfills_inspectors_and_measurement_substeps(tmp_path):
    db_path = tmp_path / "legacy.db"
    url = f"sqlite:///{db_path}"

    run_alembic(url, "upgrade", LEGACY_REVISION)
    insert_legacy_contract(db_path)
    run_alembic(url, "upgrade", "head")

    with sqlite3.connect(db_path) as conn:
        inspectors, backup = conn.execute(
            "select technical_inspectors, backup_inspector from contracts"
        ).fetchone()
        steps = conn.execute("select key, position from cycle_steps order by position").fetchall()
        substeps = conn.execute(
            "select step_key, key, status from cycle_substeps order by step_key, position"
        ).fetchall()

    assert json.loads(inspectors) == ["Fiscal Técnico Antigo"]
    assert backup is None
    assert steps == [
        ("RO", 0),
        ("REPORT", 1),
        ("MEASUREMENT", 2),
        ("POST_MEASUREMENT", 3),
    ]
    assert substeps == [
        ("MEASUREMENT", "PEDIDO", "DONE"),
        ("MEASUREMENT", "FRS", "DONE"),
        ("MEASUREMENT", "RM", "PENDING"),
        ("MEASUREMENT", "NL", "PENDING"),
        ("POST_MEASUREMENT", "NL_APPROVAL", "PENDING"),
        ("POST_MEASUREMENT", "SUPPLIER_DOCUMENTS", "PENDING"),
    ]


def test_cleanup_removes_obsolete_payment_release_substep(tmp_path):
    db_path = tmp_path / "obsolete.db"
    url = f"sqlite:///{db_path}"

    run_alembic(url, "upgrade", "e6ac72e532bd")
    now = datetime.now(UTC).isoformat()
    with sqlite3.connect(db_path) as conn:
        conn.execute(
            "insert into contracts (sap_number, object, global_value_cents, currency,"
            " manager_name, technical_inspectors, sms_required, expected_headcount,"
            " is_active, created_at, updated_at) values (?,?,?,?,?,?,?,?,?,?,?)",
            (
                "SAP-OBSOLETO",
                "Contrato com subitem obsoleto",
                1000,
                "BRL",
                "Gerente",
                "[]",
                0,
                0,
                1,
                now,
                now,
            ),
        )
        contract_id = conn.execute("select id from contracts").fetchone()[0]
        conn.execute(
            "insert into cycles (contract_id, competence, due_date, nf_protocol_pending,"
            " performance_form_done, sms_compliance_ok, created_at) values (?,?,?,?,?,?,?)",
            (contract_id, "2026-12", "2027-01-10", 0, 0, None, now),
        )
        cycle_id = conn.execute("select id from cycles").fetchone()[0]
        for position, key in enumerate(
            ("NL_APPROVAL", "PAYMENT_RELEASE", "SUPPLIER_DOCUMENTS")
        ):
            conn.execute(
                "insert into cycle_substeps (cycle_id, step_key, key, position, status)"
                " values (?,?,?,?,?)",
                (cycle_id, "POST_MEASUREMENT", key, position, "PENDING"),
            )
        conn.commit()

    run_alembic(url, "upgrade", "head")

    with sqlite3.connect(db_path) as conn:
        substeps = conn.execute(
            "select key from cycle_substeps order by position"
        ).fetchall()

    assert substeps == [("NL_APPROVAL",), ("SUPPLIER_DOCUMENTS",)]
