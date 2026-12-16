"""Origem das parcelas: célula coerente a montante da frente IceLines na época de referência.

- `origem_coerente`: posição de 2019 (x19, y19) numa célula coerente a montante nos ciclos 2-3
  (usada pelo derretimento da língua e pela travessia da linha);
- `origem`: posição na época de referência (xr, yr) numa célula coerente a montante nos ciclos
  pedidos (usada pela origem por período e pelos métodos alternativos).
As duas leem a máscara coerente (<lingua_data>/interim/mascara_coerente_celulas.parquet).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal.geometria.dominio import BOX, CEL


def origem_coerente(P: pd.DataFrame) -> np.ndarray:
    G = pd.read_parquet(caminhos.INTERIM / "mascara_coerente_celulas.parquet")
    g = G[G.cycle.isin([2, 3]) & (G.lado == "montante") & (G.cls_F15_L3 == "coerente")]
    ok = set(zip(g.i, g.j))
    i = ((P.x19 - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((P.y19 - BOX[2]) // CEL).astype(int).to_numpy()
    return np.array([(a, b) in ok for a, b in zip(i, j)])


def origem(P: pd.DataFrame, ciclos) -> np.ndarray:
    G = pd.read_parquet(caminhos.INTERIM / "mascara_coerente_celulas.parquet")
    g = G[G.cycle.isin(ciclos) & (G.lado == "montante") & (G.cls_F15_L3 == "coerente")]
    ok = set(zip(g.i, g.j))
    i = ((P.xr - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((P.yr - BOX[2]) // CEL).astype(int).to_numpy()
    return np.array([(a, b) in ok for a, b in zip(i, j)])
