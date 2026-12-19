"""Regressões de séries temporais: reta mais ciclo anual, ajustada por mínimos quadrados.

Cópia de `src/thwaites_dyn/estatistica.py` do repositório irmão `thwaites-dynamic-thinning`
(commit `12a9620`), com o corpo das funções inalterado (ver `tests/hashes_ast_origem.csv`).

O modelo é y(t) = a + b (t - centro) + c sen(2 pi t) + d cos(2 pi t), com t em anos decimais.
O centro não muda b, c nem d (só o intercepto a), mas os scripts o fixam por legibilidade.

- matriz_tendencia: a matriz de projeto do modelo.
- mqo_tendencia: ajuste de uma série, com o erro padrão formal de b (resíduos independentes).
- mqo_por_coluna: o mesmo ajuste em cada coluna de uma matriz tempo x pixel (cubos e grades).
- mqo_ar1: tendência linear por mínimos quadrados com ciclo anual (sen e cos de 2 pi t) e erro
  padrão corrigido pela autocorrelação de lag 1 dos resíduos (n efetivo = n (1 - r1) / (1 + r1),
  nunca abaixo de 5).
- taxa_janela_movel: mqo_ar1 aplicada numa janela que desliza pela série, como o dm_to_dmdt do
  IMBIE, no modo "truncate": não se calcula taxa num centro cuja janela não está coberta pelos
  dados (pontas da série ou lacuna longa), em vez de encolher a janela nas pontas.
- media_anual_janela: média de valores anuais (IOM) ponderada pela sobreposição com a janela.
"""
from __future__ import annotations

from typing import NamedTuple

import numpy as np
import pandas as pd


def matriz_tendencia(t, centro: float | None = None, ciclo_anual: bool = True) -> np.ndarray:
    """Colunas [1, t - centro, sen 2 pi t, cos 2 pi t] (as duas últimas só com ciclo_anual).
    Sem centro, usa a média de t."""
    t = np.asarray(t, float)
    colunas = [np.ones_like(t), t - (t.mean() if centro is None else centro)]
    if ciclo_anual:
        colunas += [np.sin(2 * np.pi * t), np.cos(2 * np.pi * t)]
    return np.column_stack(colunas)


class Ajuste(NamedTuple):
    beta: np.ndarray       # [a, b, c, d]: intercepto, taxa, seno, cosseno
    sigma_taxa: float      # erro padrão formal de b: sqrt(SQR / (n - p) x [(X'X)^-1]_11)
    residuo: np.ndarray

    @property
    def taxa(self) -> float:
        return float(self.beta[1])


def mqo_tendencia(t, y, centro: float | None = None, ciclo_anual: bool = True,
                  descartar_nan: bool = False) -> Ajuste:
    """Reta mais ciclo anual numa série. Com descartar_nan, ignora os pontos em que t ou y são
    NaN (o resíduo devolvido é o dos pontos usados)."""
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    if descartar_nan:
        ok = np.isfinite(t) & np.isfinite(y)
        t, y = t[ok], y[ok]
    X = matriz_tendencia(t, centro, ciclo_anual)
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    residuo = y - X @ beta
    sigma = np.sqrt(residuo @ residuo / max(len(y) - X.shape[1], 1) * np.linalg.inv(X.T @ X)[1, 1])
    return Ajuste(beta, float(sigma), residuo)


def mqo_por_coluna(t, Z, centro: float | None = None, ciclo_anual: bool = True,
                   min_validos: int | None = None, rms: bool = False):
    """Reta mais ciclo anual em cada coluna de Z (tempo x pixel).

    Colunas sem NaN são ajustadas de uma vez. Com min_validos, as colunas incompletas com pelo
    menos min_validos épocas são ajustadas uma a uma só com as épocas válidas; sem ele, colunas
    incompletas ficam NaN. Devolve beta (p x pixel, NaN onde não houve ajuste) e, com rms=True,
    também o rms do resíduo, sqrt(SQR / (n - p)), calculado só nas colunas completas.
    """
    X = matriz_tendencia(t, centro, ciclo_anual)
    Z = np.asarray(Z, float)
    p = X.shape[1]
    beta = np.full((p, Z.shape[1]), np.nan)
    validos = np.isfinite(Z)
    n_validos = validos.sum(0)
    cheio = n_validos == Z.shape[0]
    b_cheio = np.linalg.lstsq(X, Z[:, cheio], rcond=None)[0]
    beta[:, cheio] = b_cheio
    if min_validos is not None:
        for k in np.nonzero((n_validos >= min_validos) & ~cheio)[0]:
            m = validos[:, k]
            beta[:, k] = np.linalg.lstsq(X[m], Z[m, k], rcond=None)[0]
    if not rms:
        return beta
    erro = np.full(Z.shape[1], np.nan)
    residuo = Z[:, cheio] - X @ b_cheio   # com b_cheio, não com a cópia em beta: mesma conta, bit a bit, dos scripts antigos
    erro[cheio] = np.sqrt((residuo ** 2).sum(0) / (len(X) - p))
    return beta, erro


def mqo_ar1(t, y, ciclo_anual: bool = True) -> tuple[float, float, float]:
    """Tendência linear (unidade de y por ano), erro padrão corrigido por AR(1) e r1.

    Com ciclo_anual=False o modelo é só a reta (útil quando a janela é curta demais para separar
    o ciclo anual da tendência).
    """
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    X = matriz_tendencia(t, ciclo_anual=ciclo_anual)
    p = X.shape[1]
    beta = np.linalg.lstsq(X, y, rcond=None)[0]
    residuo = y - X @ beta
    r1 = np.corrcoef(residuo[:-1], residuo[1:])[0, 1] if len(residuo) > 3 else 0.0
    r1 = float(np.clip(np.nan_to_num(r1), 0, 0.99))
    n_efetivo = max(len(t) * (1 - r1) / (1 + r1), 5)
    var_res = np.sum(residuo ** 2) / max(len(t) - p, 1)
    sigma = np.sqrt(var_res * np.linalg.inv(X.T @ X)[1, 1] * len(t) / n_efetivo)
    return float(beta[1]), float(sigma), r1


def janela_coberta(t_janela: np.ndarray, centro: float, largura: float, max_lacuna: float) -> bool:
    """A janela [centro - largura/2, centro + largura/2] está coberta pelos dados?

    Nenhum trecho sem dados maior que max_lacuna (anos): nem entre observações consecutivas, nem
    entre as bordas da janela e a primeira ou a última observação.
    """
    if t_janela.size < 2:
        return False
    t_ord = np.sort(t_janela)
    ini, fim = centro - largura / 2, centro + largura / 2
    lacunas = np.r_[t_ord[0] - ini, np.diff(t_ord), fim - t_ord[-1]]
    return bool(lacunas.max() <= max_lacuna + 1e-9)


def taxa_janela_movel(
    t,
    y,
    centros,
    largura: float = 3.0,
    min_pontos: int = 8,
    max_lacuna: float = 0.5,
    ciclo_anual: bool = True,
) -> pd.DataFrame:
    """dy/dt em janela móvel: uma regressão mqo_ar1 por centro.

    Devolve uma linha por centro com taxa e sigma (NaN onde a janela não está coberta), número
    de pontos, r1 e o intervalo de dados efetivamente usado.
    """
    t = np.asarray(t, float)
    y = np.asarray(y, float)
    ok = np.isfinite(t) & np.isfinite(y)
    t, y = t[ok], y[ok]
    linhas = []
    for c in np.asarray(centros, float):
        sel = np.abs(t - c) <= largura / 2 + 1e-9
        linha = {"t": c, "taxa": np.nan, "sigma": np.nan, "n": int(sel.sum()), "r1": np.nan,
                 "t_ini": np.nan, "t_fim": np.nan}
        if sel.sum() >= min_pontos and janela_coberta(t[sel], c, largura, max_lacuna):
            taxa, sigma, r1 = mqo_ar1(t[sel], y[sel], ciclo_anual=ciclo_anual)
            linha.update(taxa=taxa, sigma=sigma, r1=r1, t_ini=t[sel].min(), t_fim=t[sel].max())
        linhas.append(linha)
    return pd.DataFrame(linhas)


def media_anual_janela(ano, valor, centro: float, largura: float, min_cobertura: float) -> tuple[float, float]:
    """Média de valores anuais (o ano a vale de a a a + 1) ponderada pela sobreposição com a
    janela. Devolve (média, fração da janela coberta); média NaN se a cobertura não basta."""
    ano = np.asarray(ano, float)
    valor = np.asarray(valor, float)
    ini, fim = centro - largura / 2, centro + largura / 2
    peso = np.clip(np.minimum(ano + 1, fim) - np.maximum(ano, ini), 0, None)
    peso[~np.isfinite(valor)] = 0
    cobertura = peso.sum() / largura
    if cobertura < min_cobertura:
        return np.nan, cobertura
    return float(np.sum(peso * np.nan_to_num(valor)) / peso.sum()), cobertura
