"""Snapshot the environment that produced the committed grid + analysis.

    python -m experiments.record_run_metadata

Writes ``results/analysis/run_metadata.json``: git commit, timestamp,
platform, and the resolved version of every pinned scientific-computing
dependency. This is a transparency record, not something the pipeline reads
back -- it lets a reader check "was this run on the environment the paper
describes" without re-deriving it from `uv.lock`.
"""

from __future__ import annotations

import json
import platform
import subprocess
import sys
from datetime import datetime, timezone
from importlib.metadata import PackageNotFoundError, version
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "results" / "analysis" / "run_metadata.json"

# The packages whose exact version could plausibly change a reported number
# (model behaviour, metric computation, or the TDC data itself).
TRACKED_PACKAGES = [
    "pytdc", "rdkit", "numpy", "pandas", "scipy", "scikit-learn",
    "catboost", "xgboost", "lightgbm", "torch", "transformers",
    "statsmodels", "matplotlib",
]


def _git(*args: str) -> str | None:
    try:
        return subprocess.run(
            ["git", *args], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except Exception:
        return None


def _package_versions() -> dict[str, str]:
    out = {}
    for pkg in TRACKED_PACKAGES:
        try:
            out[pkg] = version(pkg)
        except PackageNotFoundError:
            out[pkg] = "not installed"
    return out


def main() -> None:
    metadata = {
        "recorded_at_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "git_commit": _git("rev-parse", "HEAD"),
        "git_branch": _git("rev-parse", "--abbrev-ref", "HEAD"),
        "git_dirty": bool(_git("status", "--porcelain")),
        "python_version": sys.version.split()[0],
        "platform": platform.platform(),
        "machine": platform.machine(),
        "cpu_count": __import__("os").cpu_count(),
        "package_versions": _package_versions(),
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(metadata, indent=2) + "\n")
    print(json.dumps(metadata, indent=2))
    print(f"\nwrote {OUT.relative_to(ROOT)}")


if __name__ == "__main__":
    main()
