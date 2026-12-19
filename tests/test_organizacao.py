"""Regras da organização do repositório (ver README, "Regras da organização")."""
import ast
import re
import sys
from pathlib import Path

import pytest
import yaml

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))   # roda também sem pip install -e .

from derretimento_basal import config  # noqa: E402
from derretimento_basal.caminhos import CONFIG, ROOT  # noqa: E402

PASTAS = ["scripts/*/*.py", "analises/*/*.py", "figuras/dados/*.py"]
SCRIPTS = sorted(p for g in PASTAS for p in ROOT.glob(g))
OUTROS = sorted(ROOT.glob("figuras/relatorio/*.py")) + [ROOT / "scripts" / "marcar_etapas_feitas.py"]
PACOTE = sorted(ROOT.glob("src/derretimento_basal/**/*.py"))
SNAKEFILE = (ROOT / "Snakefile").read_text(encoding="utf-8")


def _rel(p):
    return p.relative_to(ROOT).as_posix()


def test_ha_scripts():
    assert len(SCRIPTS) >= 12


@pytest.mark.parametrize("f", SCRIPTS, ids=_rel)
def test_nome_comeca_com_verbo_e_nao_tem_numero(f):
    assert re.fullmatch(r"[a-z]+(_[a-z0-9]+)+\.py", f.name), f.name
    assert not re.match(r"L\d", f.name), f.name
    verbo = f.name.split("_")[0]
    assert verbo.endswith(("ar", "er", "ir")), f"{f.name}: o nome deve começar por um verbo no infinitivo"


def test_nomes_unicos():
    nomes = [f.stem for f in SCRIPTS]
    assert len(nomes) == len(set(nomes))


@pytest.mark.parametrize("f", SCRIPTS + OUTROS, ids=_rel)
def test_script_nao_carrega_outro_script(f):
    s = f.read_text(encoding="utf-8")
    assert "spec_from_file_location" not in s
    assert "sys.path.insert" not in s
    assert "load_step" not in s
    ast.parse(s)


@pytest.mark.parametrize("f", SCRIPTS + OUTROS, ids=_rel)
def test_script_tem_cabecalho_com_uso(f):
    doc = ast.get_docstring(ast.parse(f.read_text(encoding="utf-8")))
    assert doc
    assert "Uso (da raiz do repositório):" in doc, f.name
    assert f"python {_rel(f)}" in doc, f.name


@pytest.mark.parametrize("f", PACOTE, ids=_rel)
def test_biblioteca_compila_e_nao_importa_scripts(f):
    s = f.read_text(encoding="utf-8")
    ast.parse(s)
    assert "spec_from_file_location" not in s
    assert "sys.path.insert" not in s


COPIAS = {"nucleo_lagrangiano.py", "caixa_aterramento.py", "massa_firn_gia.py", "massa_entrada_saida.py"}


def test_biblioteca_nao_calcula_a_raiz_pela_profundidade():
    for f in PACOTE:
        if f.name != "caminhos.py" and f.name not in COPIAS:     # as cópias do irmão citam parents[1] num comentário
            assert "parents[" not in f.read_text(encoding="utf-8"), f


def test_nenhum_codigo_importa_o_irmao():
    """Sem `import thwaites_dyn` e sem os nomes antigos dos scripts do irmão: o que as etapas usam
    dele foi copiado para o pacote (tests/test_copias_irmao.py)."""
    for p in SCRIPTS + OUTROS + PACOTE:
        texto = p.read_text(encoding="utf-8")
        for no in ast.walk(ast.parse(texto)):
            if isinstance(no, ast.ImportFrom):
                assert not (no.module or "").startswith("thwaites_dyn"), p.name
            if isinstance(no, ast.Import):
                assert not any(a.name.startswith("thwaites_dyn") for a in no.names), p.name
        assert "load_external" not in texto, p.name
        assert "28b_caixa_aterramento" not in texto, p.name


# ----------------------------------------------------------------------------- Snakefile
def test_snakefile_aponta_para_arquivos_existentes():
    for rel in re.findall(r'"((?:scripts|analises|figuras)/[\w/]+\.(?:py|R))"', SNAKEFILE):
        assert (ROOT / rel).exists(), rel


def test_todo_script_esta_no_snakefile():
    faltam = [_rel(f) for f in SCRIPTS + sorted(ROOT.glob("figuras/relatorio/*.py")) if _rel(f) not in SNAKEFILE]
    assert not faltam


def test_toda_figura_do_artigo_esta_no_snakefile():
    faltam = [_rel(f) for f in ROOT.glob("figuras/artigo/*.R") if _rel(f) not in SNAKEFILE]
    assert not faltam


def test_config_do_snakefile_existe():
    for cfg in re.findall(r'\[[^\]]*\], "(\w+)", "', SNAKEFILE):
        assert (CONFIG / f"{cfg}.yaml").exists(), cfg


# ----------------------------------------------------------------------------- figuras
@pytest.mark.parametrize("f", sorted(ROOT.glob("figuras/artigo/*.R")), ids=_rel)
def test_figura_r_usa_a_lib_e_grava_figN(f):
    s = f.read_text(encoding="utf-8")
    assert re.fullmatch(r"fig(\d+|S\d+)_[a-z0-9_]+\.R", f.name), f.name
    assert 'source("figuras/lib/comum.R")' in s
    n = re.match(r"fig(\d+|S\d+)_", f.name).group(1)
    assert f'file.path(FIG, "artigo", "Fig{n}")' in s, f.name


# ----------------------------------------------------------------------------- config
YAMLS = sorted(p for p in CONFIG.glob("*.yaml") if not p.name.startswith(("caminhos", "paths")))


@pytest.mark.parametrize("y", YAMLS, ids=lambda p: p.name)
def test_secoes_do_config_sao_scripts(y):
    nomes = {f.stem for f in SCRIPTS}
    dados = yaml.safe_load(y.read_text(encoding="utf-8"))
    for sec in dados:
        if sec != "compartilhados":
            assert sec in nomes, f"{y.name}: seção {sec!r} não corresponde a nenhum script"
            config.parametros(y.stem, sec)          # sem sobreposição com compartilhados


@pytest.mark.parametrize("y", YAMLS, ids=lambda p: p.name)
def test_yaml_sem_numero_lido_como_texto(y):
    """PyYAML lê 1e3 (sem ponto) como texto: os números do config devem chegar como número."""
    def varre(v):
        if isinstance(v, dict):
            for w in v.values():
                varre(w)
        elif isinstance(v, list):
            for w in v:
                varre(w)
        elif isinstance(v, str):
            assert not re.fullmatch(r"[-+]?[\d.]+e[-+]?\d+", v), f"{y.name}: {v!r} virou texto"
    varre(yaml.safe_load(y.read_text(encoding="utf-8")))


def test_toda_chamada_a_parametros_tem_secao():
    chamadas = set()
    for f in SCRIPTS + PACOTE:
        chamadas |= set(re.findall(r'parametros\("(\w+)", "(\w+)"\)', f.read_text(encoding="utf-8")))
    assert chamadas
    for arq, etp in chamadas:
        assert config.parametros(arq, etp) is not None


def test_parametros_recusa_chave_repetida(tmp_path, monkeypatch):
    (tmp_path / "x.yaml").write_text("compartilhados:\n  A: 1\nfazer_algo:\n  A: 2\n", encoding="utf-8")
    monkeypatch.setattr(config, "CONFIG", tmp_path)
    config._arquivo.cache_clear()
    with pytest.raises(KeyError):
        config.parametros("x", "fazer_algo")
    config._arquivo.cache_clear()


# ----------------------------------------------------------------------------- pastas
def test_pastas_antigas_nao_voltaram():
    for velha in ("workflow", "results", "figures", "Report", "resources"):
        assert not (ROOT / velha).exists(), velha


# ----------------------------------------------------------------------------- estatística
REGRESSOES_DA_BIBLIOTECA = {"mqo_ar1", "taxa_janela_movel", "media_anual_janela"}


@pytest.mark.parametrize("f", SCRIPTS, ids=_rel)
def test_script_nao_redefine_regressao_da_biblioteca(f):
    """Tendência com ciclo anual e AR(1) só em derretimento_basal.estatistica."""
    arvore = ast.parse(f.read_text(encoding="utf-8"))
    nomes = {n.name.lstrip("_") for n in ast.walk(arvore) if isinstance(n, ast.FunctionDef)}
    proibidos = (nomes & REGRESSOES_DA_BIBLIOTECA) | {n for n in nomes if n.endswith("taxa_ar1")}
    assert not proibidos, f"{_rel(f)} redefine {sorted(proibidos)}: importe de derretimento_basal.estatistica"


@pytest.mark.parametrize("f", SCRIPTS, ids=_rel)
def test_script_nao_monta_a_matriz_de_tendencia_a_mao(f):
    """Reta mais ciclo anual: matriz_tendencia, mqo_tendencia ou mqo_por_coluna."""
    texto = f.read_text(encoding="utf-8")
    assert not re.search(r"(np\.c_\[|column_stack\().*np\.sin\(2 \* np\.pi", texto), (
        f"{_rel(f)} monta [1, t, sen, cos] à mão: use derretimento_basal.estatistica")
