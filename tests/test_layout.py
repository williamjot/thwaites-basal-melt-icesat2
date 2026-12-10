"""Layout checks: every step id resolves to one script, and every script compiles."""
import py_compile
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from tbm.steps import step_path  # noqa: E402

SCRIPTS = sorted((REPO / "workflow").glob("*/*.py"))


def test_step_ids_are_unique():
    ids = [re.match(r"(L\d+[a-z]?)_", p.name).group(1) for p in SCRIPTS]
    assert len(ids) == len(set(ids))
    for i in ids:
        assert step_path(f"L{int(i[1:3])}{i[3:]}").name.startswith(i + "_")


def test_scripts_compile():
    for p in SCRIPTS + sorted((REPO / "archive").glob("*.py")) + sorted((REPO / "figures").glob("*/*.py")):
        py_compile.compile(str(p), doraise=True)


def test_headers_have_run_line():
    for p in SCRIPTS:
        head = p.read_text(encoding="utf-8")[:4000]
        assert "Run (from the repository root):" in head, p.name


def test_no_hardcoded_project_paths():
    for p in SCRIPTS:
        text = p.read_text(encoding="utf-8")
        assert not re.search(r"\b(LING|PROJ|RAIZ)\b", text), p.name
