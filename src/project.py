"""Shared project paths and configuration, independent of the shell cwd."""
from pathlib import Path
import json
import yaml

ROOT = Path(__file__).resolve().parents[1]


def load_config(path: Path | None = None) -> dict:
    with (path or ROOT / "config.yaml").open(encoding="utf-8") as handle:
        return yaml.safe_load(handle)


def write_json(path: Path, value: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2, allow_nan=False), encoding="utf-8")
