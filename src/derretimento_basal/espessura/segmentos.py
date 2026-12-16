"""Segmentos coerentes 2019-2024 com espessura equivalente h_eq.

h_eq = fb - FAC(t) - corr(d)/K por segmento coerente (F 15 m, L 3 km), com d à linha InSAR do
mesmo ano. Lê os segmentos da língua no irmão (`pontos_x19.parquet`, com a posição de
2019 x19, y19) e guarda o resultado em <lingua_data>/interim/segmentos_espessura.parquet. O derretimento
da língua, a origem por período, os métodos alternativos e a travessia leem o cache; só o recalculam se ele não existir.
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.constantes import K
from derretimento_basal.espessura.hidrostatica import correcao_hidrostatica
from derretimento_basal.espessura.mascara_coerente import PRINCIPAL, classificar
from derretimento_basal.geometria.dominio import BOX, CEL
from derretimento_basal.geometria.linha_aterramento import distancia_por_ano

PONTOS_X19 = caminhos.PROJECT / "data" / "interim" / "meng_twgt" / "pontos_x19.parquet"


def fac_no_tempo(P: pd.DataFrame) -> np.ndarray:
    """FAC do IMAU-FDM (nucleo.smb_e_firn) no centro da célula de 1 km, interpolado no tempo do segmento."""
    ci = ((P.x - BOX[0]) // CEL).astype(int).to_numpy()
    cj = ((P.y - BOX[2]) // CEL).astype(int).to_numpy()
    chave = ci * 10_000 + cj
    u, inv = np.unique(chave, return_inverse=True)
    xc = BOX[0] + (u // 10_000 + 0.5) * CEL
    yc = BOX[2] + (u % 10_000 + 0.5) * CEL
    _, _, t_f, fac, _ = nucleo.smb_e_firn(xc, yc)
    ti = np.interp(P.t.values, t_f, np.arange(len(t_f)))
    k0 = np.floor(ti).astype(int)
    k1 = np.minimum(k0 + 1, len(t_f) - 1)
    w = ti - k0
    return (1 - w) * fac[k0, inv] + w * fac[k1, inv]


def estagio_segmentos() -> pd.DataFrame:
    f = caminhos.INTERIM / "segmentos_espessura.parquet"
    if f.is_file():
        return pd.read_parquet(f)
    P = pd.read_parquet(PONTOS_X19)
    P = P[(P.x >= BOX[0]) & (P.x < BOX[1]) & (P.y >= BOX[2]) & (P.y < BOX[3])]
    print(f"segmentos: {len(P)} segmentos na caixa", flush=True)
    P = classificar(P, [PRINCIPAL])
    P = P[P["coe_F15_L3"]].drop(columns=["coe_F15_L3"]).reset_index(drop=True)
    print(f"  coerentes: {len(P)}", flush=True)
    P["d"] = distancia_por_ano(P)
    P["fac"] = fac_no_tempo(P)
    corr = correcao_hidrostatica(P.d)
    P["corr"] = corr
    P["h_eq"] = P.fb - P.fac - corr / K
    P.to_parquet(f, index=False)
    return P
