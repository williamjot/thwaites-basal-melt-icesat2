"""Origem das parcelas: célula coerente a montante da frente IceLines na época de referência.

- `origem_coerente`: posição de 2019 (x19, y19) numa célula coerente a montante nos ciclos 2-3
  (antes em L05; usada também por L09);
- `origem`: posição na época de referência (xr, yr) numa célula coerente a montante nos ciclos
  pedidos (antes em L05c; usada também por L08).
As duas leem a máscara de L02 (<lingua_data>/interim/L2_celulas.parquet).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal.geometria.dominio import BOX, CEL


def origem_coerente(P: pd.DataFrame) -> np.ndarray:
    G = pd.read_parquet(caminhos.INTERIM / "L2_celulas.parquet")
    g = G[G.cycle.isin([2, 3]) & (G.lado == "montante") & (G.cls_F15_L3 == "coerente")]
    ok = set(zip(g.i, g.j))
    i = ((P.x19 - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((P.y19 - BOX[2]) // CEL).astype(int).to_numpy()
    return np.array([(a, b) in ok for a, b in zip(i, j)])


def origem(P: pd.DataFrame, ciclos) -> np.ndarray:
    G = pd.read_parquet(caminhos.INTERIM / "L2_celulas.parquet")
    g = G[G.cycle.isin(ciclos) & (G.lado == "montante") & (G.cls_F15_L3 == "coerente")]
    ok = set(zip(g.i, g.j))
    i = ((P.xr - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((P.yr - BOX[2]) // CEL).astype(int).to_numpy()
    return np.array([(a, b) in ok for a, b in zip(i, j)])
