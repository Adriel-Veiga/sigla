import argparse

from app.db import SessionLocal
from app.services.auth import reset_account
from app.services.contracts import clear_contracts


def _confirm(prompt: str, skip: bool) -> bool:
    if skip:
        return True
    answer = input(f"{prompt} Digite SIM para continuar: ")
    return answer.strip() == "SIM"


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        prog="python -m app.manage",
        description="Comandos de manutenção do SIGLA.",
    )
    subparsers = parser.add_subparsers(dest="command", required=True)

    reset = subparsers.add_parser(
        "reset-account",
        help="apaga a conta e as sessões para permitir um novo cadastro",
    )
    reset.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="não pede confirmação",
    )

    clear = subparsers.add_parser(
        "clear-contracts",
        help="apaga todos os contratos, colaboradores e ciclos",
    )
    clear.add_argument(
        "-y",
        "--yes",
        action="store_true",
        help="não pede confirmação",
    )
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if args.command == "reset-account":
        if not _confirm("Isso apaga a conta e as sessões do SIGLA.", args.yes):
            print("Operação cancelada.")
            return 1

        with SessionLocal() as session:
            reset_account(session)

        print("Conta removida. O próximo acesso pedirá um novo cadastro.")
        return 0

    if args.command == "clear-contracts":
        if not _confirm(
            "Isso apaga TODOS os contratos, colaboradores e ciclos.", args.yes
        ):
            print("Operação cancelada.")
            return 1

        with SessionLocal() as session:
            removed = clear_contracts(session)

        print(f"{removed} contrato(s) removido(s).")
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
