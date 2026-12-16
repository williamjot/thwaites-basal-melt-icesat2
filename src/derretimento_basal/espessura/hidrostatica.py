"""Erro da espessura hidrostática contra o radar e correção derivada dela.

- `curva`: mediana entre voos da mediana por voo, por faixa de 1 km de distância à linha
  (usada por avaliar_erro_hidrostatico e avaliar_erro_hidrostatico_coerente).
- `correcao_hidrostatica`: correção da hidrostática (outputs/tables/erro_hidrostatico_coerente_curva.csv) aplicada a 0-5 km da
  linha; fora dessa faixa é zero. h_eq = fb - FAC - corr / K.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos

BINS = np.arange(-5.0, 30.01, 1.0)          # km


def curva(D: pd.DataFrame, bins=BINS) -> pd.Series:
    """Mediana entre voos da mediana por voo em cada faixa de 1 km."""
    D = D.assign(b=pd.cut(D.d, bins, labels=(bins[:-1] + 0.5)))
    porvoo = D.groupby(["b", "voo"], observed=True).dH.median().reset_index()
    return porvoo.groupby("b", observed=True).dH.agg(["median", "size"])


def correcao_hidrostatica(d) -> np.ndarray:
    """Correção (m) da curva de erro hidrostático para cada distância d (km): interpolada a 0-5 km, zero fora."""
    c = pd.read_csv(caminhos.OUTT / "erro_hidrostatico_coerente_curva.csv")
    cb, cv = c.b.to_numpy(float), c["median"].to_numpy()
    sel = (cb > 0) & (cb < 5)
    return np.where((d >= 0) & (d <= 5), np.interp(d, cb[sel], cv[sel]), 0.0)
