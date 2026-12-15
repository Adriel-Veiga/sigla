import argparse

from app.db import SessionLocal
from app.services.auth import reset_account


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
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)

    if not args.yes:
        answer = input(
            "Isso apaga a conta e as sessões do SIGLA. Digite SIM para continuar: "
        )
        if answer.strip() != "SIM":
            print("Operação cancelada.")
            return 1

    with SessionLocal() as session:
        reset_account(session)

    print("Conta removida. O próximo acesso pedirá um novo cadastro.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
