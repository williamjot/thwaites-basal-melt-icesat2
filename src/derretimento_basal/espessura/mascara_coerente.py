"""Classificação de gelo coerente ao longo da trilha e agregação em células (método de L02).

Um segmento é espesso quando o bordo livre fb = h - geoide + 1,65 m é >= F; um trecho coerente é
uma sequência de segmentos espessos com buracos <= GAP e comprimento >= L. As células de 1 km
recebem a fração de segmentos coerentes por ciclo: coerente (>= 80 %), mélange/água (< 20 %),
mista; sem dado abaixo de N_MIN segmentos.

Antes em L02. L05 e L10 usavam só a configuração principal (F = 15 m, L = 3 km) trocando a lista
global `L2.CONFIGS`; aqui ela é o argumento `configs` (o padrão é a principal).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal.constantes import MDT
from derretimento_basal.geometria.dominio import BOX, CEL

GAP = 300.0                       # m, maior buraco dentro de um trecho coerente
N_MIN = 20                        # segmentos mínimos por célula e ciclo
PRINCIPAL = (15.0, 3000.0)        # (F, L) da configuração principal (pré-registro, L2)


def trechos(d: np.ndarray, esp: np.ndarray, L: float) -> np.ndarray:
    """d: distância ao longo da trilha (crescente); esp: segmento espesso. Devolve coerente por ponto."""
    out = np.zeros(len(d), bool)
    idx = np.where(esp)[0]
    if not len(idx):
        return out
    quebra = np.where(np.diff(d[idx]) > GAP)[0]
    ini = np.r_[0, quebra + 1]
    fim = np.r_[quebra, len(idx) - 1]
    for a, b in zip(ini, fim):
        if d[idx[b]] - d[idx[a]] >= L:
            out[idx[a]:idx[b] + 1] = esp[idx[a]:idx[b] + 1]
    return out


def classificar(P: pd.DataFrame, configs=(PRINCIPAL,)) -> pd.DataFrame:
    """Uma coluna coe_F<F>_L<L km> por configuração (F, L) de `configs`, mais o bordo livre fb."""
    P = P.sort_values(["rgt", "cycle", "beam", "t"]).reset_index(drop=True)
    fb = (P.h - P.geoid_h - MDT).to_numpy()
    passe = (P.rgt.astype(np.int64) * 1000 + P.cycle.astype(np.int64) * 10 + P.beam.astype(np.int64)).to_numpy()
    x, y = P.x.to_numpy(), P.y.to_numpy()
    passo = np.r_[0.0, np.hypot(np.diff(x), np.diff(y))]
    novo = np.r_[True, passe[1:] != passe[:-1]]
    passo[novo] = 0.0
    d = np.cumsum(passo)
    lim = np.r_[np.where(novo)[0], len(P)]
    for F, L in configs:
        esp = fb >= F
        coe = np.zeros(len(P), bool)
        for a, b in zip(lim[:-1], lim[1:]):
            coe[a:b] = trechos(d[a:b] - d[a], esp[a:b], L)
        P[f"coe_F{F:.0f}_L{L/1e3:.0f}"] = coe
    P["fb"] = fb
    return P


def celulas(P: pd.DataFrame) -> pd.DataFrame:
    P = P[(P.x >= BOX[0]) & (P.x < BOX[1]) & (P.y >= BOX[2]) & (P.y < BOX[3])].copy()
    P["i"] = ((P.x - BOX[0]) // CEL).astype(int)
    P["j"] = ((P.y - BOX[2]) // CEL).astype(int)
    cols = [c for c in P.columns if c.startswith("coe_")]
    G = P.groupby(["cycle", "i", "j"]).agg(t=("t", "mean"), n=("t", "size"), fb_med=("fb", "median"),
                                            **{c: (c, "mean") for c in cols}).reset_index()
    G = G[G.n >= N_MIN]
    G["x"] = BOX[0] + (G.i + 0.5) * CEL
    G["y"] = BOX[2] + (G.j + 0.5) * CEL
    for c in cols:
        G[c.replace("coe_", "cls_")] = np.select([G[c] >= 0.8, G[c] < 0.2], ["coerente", "melange"], "mista")
    return G
