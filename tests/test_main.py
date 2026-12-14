import pytest

from main import resolve_env


def test_resolve_env():
    assert resolve_env(["main.py", "run", "--env=prod"]) == "prod"
    assert resolve_env(["main.py", "run", "--env", "dev"], default="prod") == "dev"
    assert resolve_env(["main.py", "run"], default="prod") == "prod"


def test_resolve_env_rejects_unknown():
    with pytest.raises(SystemExit):
        resolve_env(["main.py", "run", "--env=test"])
    with pytest.raises(SystemExit):
        resolve_env(["main.py"])
