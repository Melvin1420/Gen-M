from __future__ import annotations

from pathlib import Path

from gen_m.core.config import Settings


def test_env_file_is_absolute_and_points_at_repo_root():
    env_file = Path(str(Settings.model_config["env_file"]))
    assert env_file.is_absolute()
    assert env_file.name == ".env"
    assert (env_file.parent / "pyproject.toml").exists()
