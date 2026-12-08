"""Shared output helpers for reproducible project runs."""
import os
from pathlib import Path
from src.project import ROOT, write_json

os.environ.setdefault("MPLCONFIGDIR", str(ROOT / ".cache/matplotlib"))
os.environ.setdefault("OMP_NUM_THREADS", "1")
os.environ.setdefault("OPENBLAS_NUM_THREADS", "1")
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

ART = ROOT / "artifacts"
PROCESSED = ROOT / "data/processed"
TABLES = ROOT / "reports/tables"
FIGURES = ROOT / "reports/figures"


def setup():
    for directory in (ART, PROCESSED, TABLES, FIGURES):
        directory.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", font="DejaVu Sans")


def table(frame, name):
    frame.to_csv(TABLES / f"{name}.csv", index=False, encoding="utf-8-sig")


def figure(fig, name):
    fig.tight_layout()
    fig.savefig(FIGURES / f"{name}.png", dpi=160, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def log(message):
    print(message, flush=True)
