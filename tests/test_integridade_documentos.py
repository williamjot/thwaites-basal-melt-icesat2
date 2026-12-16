"""Integridade número × tabela: cada número-chave dos textos confere com `outputs/tables/`.

Cada linha de `tests/afirmacoes.csv` diz: neste arquivo de texto (`arquivo`), o trecho literal
(`trecho`) traz um número; a expressão `calculo` o recalcula a partir de `outputs/tables/` (ou de
`outputs/figures/dados/`, quando a tabela de origem ainda não é gerada por script) e, arredondado a
`casas`, ele deve coincidir com `esperado`.

Escopo: `README.md`, `docs/relatorio/relatorio.tex`, `docs/metodos/metodos.md`.
Ficam de fora os cadernos (`notebooks/`), que têm teste próprio, e `docs/ESCOLHAS.md`.

Divergências conhecidas entre texto e tabela ficam como `xfail(strict=True)` com o código `DIV-xx`
do relatório I2c. Nada é corrigido em silêncio: quando o texto ou a tabela forem corrigidos, o
xfail vira XPASS e o teste falha até que a marca seja retirada.

Colunas de `tests/afirmacoes.csv`: id, arquivo (relativo à raiz do repositório), trecho (literal,
deve existir no arquivo), calculo, esperado (literal Python), casas (vazio = comparação exata) e
xfail (vazio, ou "DIV-xx: motivo").

Rodar (da raiz do repositório): PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider tests
"""
from __future__ import annotations

import ast
import builtins
import csv
import math
import re
from functools import lru_cache
from pathlib import Path

import pandas as pd
import pytest

REPO = Path(__file__).resolve().parents[1]
TAB = REPO / "outputs" / "tables"
FIG = REPO / "outputs" / "figures" / "dados"
RHO_I = 917.0  # kg/m3, gelo
RHO_W = 1028.0  # kg/m3, água do mar


# --------------------------------------------------------------------------------------------
# leitura dos textos e das tabelas
# --------------------------------------------------------------------------------------------
@lru_cache(maxsize=None)
def doc(rel: str) -> str:
    """Texto de um arquivo, sem os comentários do LaTeX."""
    t = (REPO / rel).read_text(encoding="utf-8")
    if rel.endswith(".tex"):
        t = "\n".join(re.sub(r"(?<!\\)%.*", "", ln) for ln in t.splitlines())
    return t


@lru_cache(maxsize=None)
def tab(nome: str) -> pd.DataFrame:
    return pd.read_csv(TAB / nome, encoding="utf-8")


@lru_cache(maxsize=None)
def fig(nome: str) -> pd.DataFrame:
    return pd.read_csv(FIG / nome, encoding="utf-8")


def _um(df: pd.DataFrame, col: str):
    if len(df) != 1:
        raise ValueError(f"filtro devolveu {len(df)} linhas (esperado 1) para {col}")
    return df[col].iloc[0]


# ---------- auxiliares: cada um = um CSV e um filtro que devolve uma linha ----------
def periodo(per, cor, setor, faixa, col="m", div="p"):
    d = tab("derretimento_periodo_faixas.csv")
    return _um(d[(d.periodo == per) & (d.correcao == cor) & (d["div"] == div) & (d.setor == setor) & (d.faixa == faixa)], col)


def periodo_delta(par, cor, setor, faixa, col="delta", div="p"):
    d = tab("derretimento_periodo_delta.csv")
    return _um(d[(d.par == par) & (d.correcao == cor) & (d["div"] == div) & (d.setor == setor) & (d.faixa == faixa)], col)


def periodo_origem(col):
    return _um(tab("derretimento_periodo_origem.csv"), col)


def travessia(cor, setor, faixa, col="m", dur=2.0):
    d = tab("travessia_linha_faixas.csv")
    return _um(d[(d.duracao_min == dur) & (d.correcao == cor) & (d.setor == setor) & (d.faixa == faixa)], col)


def travessia_0a5(cor, setor, col="m_0_5", dur=2.0):
    d = tab("travessia_linha_0a5km.csv")
    return _um(d[(d.duracao_min == dur) & (d.correcao == cor) & (d.setor == setor)], col)


def origem_delta(cor, div, reg, faixa, col):
    d = tab("origem_periodo_delta.csv")
    return _um(d[(d.correcao == cor) & (d.divergencia == div) & (d.regiao == reg) & (d.faixa == faixa)], col)


def origem_faixas(per, cor, div, reg, faixa, col):
    d = tab("origem_periodo_faixas.csv")
    return _um(d[(d.periodo == per) & (d.correcao == cor) & (d.divergencia == div) & (d.regiao == reg) & (d.faixa == faixa)], col)


def lingua_sens(versao, faixa, col):
    d = tab("derretimento_faixas_lingua_sensibilidade.csv")
    return _um(d[(d.versao == versao) & (d.faixa == faixa)], col)


def lingua_total(faixa, col):
    return _um(tab("derretimento_faixas_total_lingua.csv").query("faixa == @faixa"), col)


def lingua_periodos(per, faixa, col="m_media"):
    d = tab("derretimento_periodos_lingua.csv")
    return _um(d[(d.periodo == per) & (d.faixa == faixa)], col)


def alt_caixa(setor, cor, col):
    d = tab("metodos_alternativos_caixa.csv")
    return _um(d[(d.setor == setor) & (d.correcao == cor)], col)


def alt_curva(per, cor, col):
    d = tab("metodos_alternativos_curva.csv")
    return _um(d[(d.periodo == per) & (d.correcao == cor)], col)


def alt_curva_delta(cor, par, col):
    d = tab("metodos_alternativos_curva_delta.csv")
    return _um(d[(d.correcao == cor) & (d.parametro == par)], col)


def mascara(F, L, col):
    d = tab("mascara_coerente_resumo.csv")
    return _um(d[(d.F == F) & (d.L == L)], col)


def mascara_conf(ciclo, col, F=15.0, L=3000.0):
    d = tab("mascara_coerente_conferencia.csv")
    return _um(d[(d.F == F) & (d.L == L) & (d.cycle == ciclo)], col)


def hidro(faixa, col):
    return _um(tab("erro_hidrostatico_validacao.csv").query("faixa == @faixa"), col)


def hidro_coerente(faixa, col):
    return _um(tab("erro_hidrostatico_coerente_validacao.csv").query("faixa == @faixa"), col)


def consistencia(chave):
    d = tab("base_espessura_consistencia.csv")
    v = _um(d[d.iloc[:, 0] == chave], "valor")
    try:
        return float(v)
    except ValueError:
        return v == "True"


def linha_composta(setor, ano, col):
    d = tab("base_espessura_linha_composta.csv")
    return _um(d[(d.setor == setor) & (d.ano == ano)], col)


def linha_composta_faixa(setor, col, fn):
    d = tab("base_espessura_linha_composta.csv")
    return getattr(d[d.setor == setor][col], fn)()


def area_caixa(col, fn="mean"):
    return getattr(tab("caixa_fluxo_area.csv")[col], fn)()


def cx(caixa, col):
    d = tab("caixa_fluxo/caixa_resumo.csv")
    return _um(d[d.caixa == caixa], col)


def anual(caixa, col):
    d = tab("caixa_fluxo/caixa_balanco_anual.csv")
    return d[(d.caixa == caixa) & (d.boot == "central")][col].mean()


def mpa(gt, area_km2):
    """Gt/a -> m/a de gelo sobre `area_km2`."""
    return gt * 1e12 / (RHO_I * area_km2 * 1e6)


def caixa_medida():
    return mpa(alt_caixa("tronco", "com", "M_b_Gta"), area_caixa("area_flut_km2"))


def caixa_medida_sig():
    return mpa(alt_caixa("tronco", "com", "sig_M_b"), area_caixa("area_flut_km2"))


def caixa_bm():
    return mpa(cx("RM5_tronco", "M_b"), area_caixa("area_flut_km2"))


def caixa_bm_sig():
    return mpa(cx("RM5_tronco", "s_M_b_corr"), area_caixa("area_flut_km2"))


def r5(x):
    """Arredonda a múltiplos de 5 (espessuras da travessia da linha)."""
    return round(x / 5.0) * 5.0


def corr_metades():
    """Correlação de Pearson entre as metades de RGT (par × ímpar), células da língua com as duas."""
    c = fig("lingua_celulas.csv")[["m_par", "m_impar"]].dropna()
    return float(c.m_par.corr(c.m_impar))


def n_metades():
    """Número de células da língua com as duas metades de RGT."""
    return int(len(fig("lingua_celulas.csv")[["m_par", "m_impar"]].dropna()))


_NOMES_PERMITIDOS = {
    "tab": tab, "fig": fig, "periodo": periodo, "periodo_delta": periodo_delta, "periodo_origem": periodo_origem, "travessia": travessia, "travessia_0a5": travessia_0a5, "origem_delta": origem_delta, "origem_faixas": origem_faixas, "lingua_sens": lingua_sens, "lingua_total": lingua_total, "lingua_periodos": lingua_periodos, "alt_caixa": alt_caixa, "alt_curva": alt_curva, "alt_curva_delta": alt_curva_delta, "mascara": mascara, "mascara_conf": mascara_conf, "hidro": hidro, "hidro_coerente": hidro_coerente, "consistencia": consistencia, "linha_composta": linha_composta, "linha_composta_faixa": linha_composta_faixa, "area_caixa": area_caixa, "cx": cx, "anual": anual, "mpa": mpa, "caixa_medida": caixa_medida, "caixa_medida_sig": caixa_medida_sig, "caixa_bm": caixa_bm, "caixa_bm_sig": caixa_bm_sig, "r5": r5, "corr_metades": corr_metades, "n_metades": n_metades, "math": math, "K": RHO_W / (RHO_W - RHO_I),
}
_BUILTINS = {n: getattr(builtins, n) for n in ("abs", "float", "int", "round", "tuple", "bool", "len", "sum", "min", "max", "all")}


def calcula(expr: str):
    """Avalia a expressão da coluna `calculo` só com os auxiliares acima (sem builtins livres)."""
    return eval(expr, {"__builtins__": _BUILTINS, **_NOMES_PERMITIDOS})  # noqa: S307 (CSV versionado)


# --------------------------------------------------------------------------------------------
# registro de afirmações: tests/afirmacoes.csv
# --------------------------------------------------------------------------------------------
def _carrega_afirmacoes() -> list:
    linhas = []
    with (Path(__file__).parent / "afirmacoes.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            casas = int(r["casas"]) if r["casas"] != "" else None
            par = (r["id"], r["arquivo"], r["trecho"], r["calculo"], ast.literal_eval(r["esperado"]), casas)
            marcas = [pytest.mark.xfail(strict=True, reason=r["xfail"])] if r["xfail"] else []
            linhas.append(pytest.param(*par, marks=marcas, id=r["id"]))
    return linhas


AFIRMACOES = _carrega_afirmacoes()


def _confere(valor, esperado, casas) -> bool:
    if casas is None:
        return valor == esperado
    return abs(round(float(valor), casas) - esperado) < 1e-9


@pytest.mark.parametrize("ident,arquivo,trecho,calculo,esperado,casas", AFIRMACOES)
def test_numero_do_texto_bate_com_tabela(ident, arquivo, trecho, calculo, esperado, casas):
    assert trecho in doc(arquivo), f"[{ident}] trecho não encontrado em {arquivo}: {trecho!r}"
    valor = calcula(calculo)
    assert _confere(valor, esperado, casas), f"[{ident}] texto={esperado} tabela={valor}"


def test_ids_unicos_e_arquivos_no_escopo():
    ids = [p.values[0] for p in AFIRMACOES]
    assert len(ids) == len(set(ids))
    escopo = {"README.md", "docs/relatorio/relatorio.tex", "docs/metodos/metodos.md"}
    assert {p.values[1] for p in AFIRMACOES} <= escopo
