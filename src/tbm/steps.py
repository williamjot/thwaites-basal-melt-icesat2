"""Import one workflow step from another by its identifier (e.g. ``load_step("L7")``).

Steps are plain scripts in workflow/<theme>/Lnn[x]_<name>.py. Several steps reuse functions of
earlier ones (masks, domains, thickness conversion); this loader finds the file by identifier so
that the theme folders can be reorganised without editing the callers. Each step is executed
once per process and cached.
"""
from __future__ import annotations

import importlib.util
import re
import sys
from functools import lru_cache
from pathlib import Path
from types import ModuleType

from . import paths

WORKFLOW = paths.REPO / "workflow"


def _exec(name: str, path: Path) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, path)
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


def step_path(step_id: str) -> Path:
    m = re.fullmatch(r"L(\d+)([a-z]?)", step_id)
    if not m:
        raise ValueError(f"step id must look like 'L7' or 'L14b', got {step_id!r}")
    stem = f"L{int(m.group(1)):02d}{m.group(2)}"
    hits = sorted(WORKFLOW.glob(f"*/{stem}_*.py"))
    if len(hits) != 1:
        raise FileNotFoundError(f"{stem}: expected one script in workflow/*/, found {len(hits)}")
    return hits[0]


@lru_cache(maxsize=None)
def load_step(step_id: str) -> ModuleType:
    name = f"step_{step_id}"
    if name in sys.modules:  # already loaded, possibly by the loader of the companion repository
        return sys.modules[name]
    return _exec(name, step_path(step_id))


@lru_cache(maxsize=None)
def load_external(script: str) -> ModuleType:
    """Load a script of the companion project (paths.PROJECT) by file stem, wherever it sits."""
    hits = [p for p in paths.PROJECT.rglob(f"{script}.py")
            if "LINGUA" not in p.parts and "__pycache__" not in p.parts]
    if len(hits) != 1:
        raise FileNotFoundError(f"{script}.py: expected one file under {paths.PROJECT}, found {len(hits)}")
    return _exec(f"ext_{script}", hits[0])
