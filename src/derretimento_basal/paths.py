"""Directory layout of the workflow.

Code and small results live in this repository. Large inputs (ICESat-2 extracts, auxiliary
grids, intermediate parquet files) live outside it; their locations are read from
config/paths.yaml (copy config/paths.example.yaml and edit). Environment variables with the
same names in upper case (LINGUA_DATA, PROJECT_DIR, WORKSPACE_DIR) override the file.
"""
from __future__ import annotations

import os
from pathlib import Path

import yaml

REPO = Path(__file__).resolve().parents[2]


def _config() -> dict:
    for name in ("paths.yaml", "paths.example.yaml"):
        f = REPO / "config" / name
        if f.exists():
            with open(f, encoding="utf-8") as fh:
                return yaml.safe_load(fh) or {}
    return {}


_CFG = _config()


def _dir(key: str) -> Path:
    value = os.environ.get(key.upper()) or _CFG.get(key)
    if not value:
        raise KeyError(f"set '{key}' in config/paths.yaml or the {key.upper()} environment variable")
    return Path(value).expanduser()


# External inputs
DATA = _dir("lingua_data")            # ICESat-2 extracts and intermediate files of this workflow
INTERIM = DATA / "interim"            # intermediate products (parquet, npz, logs of long runs)
ATL03_2M = DATA / "atl03_2m"          # ATL03 photons aggregated in 2-m along-track boxes (step L14)
PROJECT = _dir("project_dir")         # companion basin-scale project (auxiliary grids, ATL06 store)
WORKSPACE = _dir("workspace_dir")     # shared datasets (BedMachine, ATL15, ocean, Sentinel-1 RTC)

# Results written by this repository
RESULTS = REPO / "results"
TABLES = RESULTS / "tables"           # test results and summary tables
FIGDATA = RESULTS / "figure_data"     # CSV files read by the R figure scripts
FIGURES = RESULTS / "figures"         # rendered figures (PDF, PNG previews)
LOGS = RESULTS / "logs"
DOCS = REPO / "docs"
RESOURCES = REPO / "resources"        # small static files from the companion project

for _d in (TABLES, FIGDATA, FIGURES, LOGS):
    _d.mkdir(parents=True, exist_ok=True)
