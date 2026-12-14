"""Checagens de organização: cada identificador de etapa leva a um script, todo script compila, e
nenhum código importa o repositório irmão (o que as etapas usam dele foi copiado para o pacote)."""
import ast
import py_compile
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(REPO / "src"))

from derretimento_basal.mapa_etapas import ETAPAS  # noqa: E402
from derretimento_basal.steps import id_canonico, step_path  # noqa: E402

SCRIPTS = sorted((REPO / "workflow").glob("*/*.py"))
PACOTE = sorted((REPO / "src" / "derretimento_basal").glob("*.py"))


def test_mapa_cobre_todos_os_scripts():
    do_mapa = {(REPO / c).resolve() for c in ETAPAS.values()}
    assert do_mapa == {p.resolve() for p in SCRIPTS}
    assert len(set(ETAPAS.values())) == len(ETAPAS)


def test_identificadores_resolvem():
    for i, c in ETAPAS.items():
        assert step_path(i) == REPO / c
        assert id_canonico(i) == i
    assert step_path("L5") == step_path("L05")
    assert step_path("L5c") == step_path("L05c")


def test_scripts_compile():
    for p in SCRIPTS + PACOTE + sorted((REPO / "figures").glob("*/*.py")):
        py_compile.compile(str(p), doraise=True, cfile=str(REPO / "results" / "logs" / "_teste.pyc"))
    (REPO / "results" / "logs" / "_teste.pyc").unlink()


def test_headers_have_run_line():
    for p in SCRIPTS:
        head = p.read_text(encoding="utf-8")[:4000]
        assert "Run (from the repository root):" in head, p.name
        assert f"python {p.relative_to(REPO).as_posix()}" in head, p.name


def test_no_hardcoded_project_paths():
    import re
    for p in SCRIPTS:
        text = p.read_text(encoding="utf-8")
        assert not re.search(r"\b(LING|PROJ|RAIZ)\b", text), p.name


def test_nenhum_codigo_importa_o_irmao():
    """Sem `import thwaites_dyn`, sem `load_external` e sem os nomes antigos dos scripts do irmão."""
    for p in SCRIPTS + PACOTE:
        texto = p.read_text(encoding="utf-8")
        for no in ast.walk(ast.parse(texto)):
            if isinstance(no, ast.ImportFrom):
                assert not (no.module or "").startswith("thwaites_dyn"), p.name
            if isinstance(no, ast.Import):
                assert not any(a.name.startswith("thwaites_dyn") for a in no.names), p.name
        assert "load_external" not in texto, p.name
        assert "40_meng_replica" not in texto and "28b_caixa_aterramento" not in texto, p.name


def test_docs_e_snakefile_repetem_o_mapa():
    mapa = (REPO / "docs" / "MAPA_ETAPAS.md").read_text(encoding="utf-8")
    snake = (REPO / "Snakefile").read_text(encoding="utf-8")
    for i, c in ETAPAS.items():
        pasta, nome = c.rsplit("/", 1)
        assert f"`{i}`" in mapa and f"`{nome}`" in mapa and f"`{pasta}/`" in mapa, i
        assert c in snake, i
