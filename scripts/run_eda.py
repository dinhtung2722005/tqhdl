"""Run step 3: raw-data audit and descriptive analysis (no model training)."""
from pathlib import Path
import json
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.project import ROOT, load_config
from src.data.exploration import run_exploration


if __name__ == "__main__":
    try:
        summary = run_exploration(load_config(), ROOT)
    except ValueError as error:
        print(f"Audit stopped: {error}", file=sys.stderr)
        raise SystemExit(2)
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    print(f"Report: {ROOT / 'reports/eda_report.html'}")
