import os
import subprocess
import sys
from pathlib import Path

BACKEND_DIR = Path(__file__).resolve().parents[1]


def test_alembic_env_accepts_percent_encoded_password():
    env = {
        **os.environ,
        "SIGLA_DATABASE_URL": (
            "postgresql+pg8000://postgres:p%3Fw%24c%2Cd%3De"
            "@aws-0-us-west-2.pooler.supabase.com:5432/postgres"
        ),
    }

    result = subprocess.run(
        [sys.executable, "-m", "alembic", "upgrade", "head", "--sql"],
        cwd=BACKEND_DIR,
        capture_output=True,
        text=True,
        env=env,
        check=False,
    )

    assert result.returncode == 0, result.stderr
