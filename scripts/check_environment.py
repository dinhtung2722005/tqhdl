"""Import-check the project stack and record the actual environment."""
from pathlib import Path
from datetime import datetime, timezone
import importlib
from importlib.metadata import version
import json
import platform
import os
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from src.project import ROOT, load_config, write_json
os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache/matplotlib"))

PACKAGES = {
    "pandas": "pandas", "numpy": "numpy", "scipy": "scipy", "scikit-learn": "sklearn",
    "matplotlib": "matplotlib", "seaborn": "seaborn", "plotly": "plotly", "mlxtend": "mlxtend",
    "networkx": "networkx", "streamlit": "streamlit", "PyYAML": "yaml", "pyarrow": "pyarrow",
    "ipykernel": "ipykernel", "nbformat": "nbformat", "pytest": "pytest", "truststore": "truststore",
}


if __name__ == "__main__":
    versions = {}
    for distribution, module in PACKAGES.items():
        importlib.import_module(module)
        versions[distribution] = version(distribution)
    config = load_config()
    result = {
        "checked_at_utc": datetime.now(timezone.utc).isoformat(),
        "python": platform.python_version(), "executable": sys.executable,
        "platform": platform.platform(), "random_state": config["project"]["random_state"],
        "all_imports_ok": True, "packages": versions,
    }
    write_json(ROOT / "reports/environment.json", result)
    print(json.dumps(result, ensure_ascii=False, indent=2))
