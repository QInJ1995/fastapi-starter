import os
import subprocess
import sys
from pathlib import Path

import pytest

from main import resolve_env


def test_resolve_env():
    assert resolve_env(["main.py", "run", "--env=prod"]) == "prod"
    assert resolve_env(["main.py", "run", "--env", "dev"], default="prod") == "dev"
    assert resolve_env(["main.py", "run"], default="prod") == "prod"


def test_app_starts_without_database():
    env = os.environ.copy()
    env["DATABASE_TYPE"] = ""
    env["ENVIRONMENT"] = "dev"
    env["PYTHONPATH"] = str(Path(__file__).resolve().parents[1])
    script = """
import os
os.environ["DATABASE_TYPE"] = ""
from fastapi.testclient import TestClient
from app import create_app
with TestClient(create_app()) as client:
    assert client.get("/health").status_code == 200
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/api/v1/demo/item/list").status_code == 404
"""
    result = subprocess.run([sys.executable, "-c", script], env=env, capture_output=True, text=True)
    assert result.returncode == 0, result.stderr


def test_resolve_env_rejects_unknown():
    with pytest.raises(SystemExit):
        resolve_env(["main.py", "run", "--env=test"])
    with pytest.raises(SystemExit):
        resolve_env(["main.py"])
