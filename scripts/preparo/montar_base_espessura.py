"""Base de espessura 2019,0-2026,72 a partir da base ATL06 (montar_base_atl06).

Mantém quality 0 e a classificação de gelo coerente (F = 15 m, L = 3 km).
h = h_li - tide_ocean - dac; fb = h - geoide + 1,65; d = distância assinada à linha de aterramento
InSAR do ano (a linha de 2025 vale para 2026). Ar no firn (FAC): IMAU até 2023,98, depois
IMAU(2023,98) + anomalia do GEMB, constante após 2025,96; só GEMB como sensibilidade. Correção
hidrostática aplicada a 0-5 km; h_eq = fb - FAC - corr/K. Velocidade ITS_LIVE 2019-2025
(forcantes.velocidade.usar_velocidade).

Duas conferências: 1 (consistência com a base de segmentos 2019-2024 em 2019,0-2023,99) e 2 (deslocamento das
posições de 2019 quando a velocidade passa de 2019-22 para 2019-25).

Com --refazer-d, refaz só d, a correção e h_eq com a linha composta, guardando em d_ano
a distância à linha do próprio ano.

Entradas: <lingua_data>/interim/base_atl06.parquet, segmentos_espessura.parquet; outputs/tables/erro_hidrostatico_coerente_curva.csv;
          grades de FAC do irmão
Saídas:   <lingua_data>/interim/base_espessura_segmentos.parquet, base_espessura_celulas.parquet; outputs/tables/base_espessura_consistencia.csv

Uso (da raiz do repositório):
    python scripts/preparo/montar_base_espessura.py [--refazer-d]
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.config import parametros
from derretimento_basal.constantes import K
from derretimento_basal.derretimento.lagrangiano import advectar_em_blocos
from derretimento_basal.espessura.hidrostatica import correcao_hidrostatica
from derretimento_basal.espessura.mascara_coerente import PRINCIPAL, celulas, classificar
from derretimento_basal.forcantes.velocidade import usar_velocidade
from derretimento_basal.geometria.dominio import BOX, CEL
from derretimento_basal.geometria.linha_aterramento import distancia_composta, distancia_por_ano

INT, TAB = caminhos.INTERIM, caminhos.OUTT
PAR = parametros("preparo", "montar_base_espessura")
T_FAC_IMAU = PAR["T_FAC_IMAU"]      # último tempo do IMAU-FDM antes da emenda com o GEMB


def carregar() -> pd.DataFrame:
    import pyarrow.parquet as pq
    cols = ["rgt", "cycle", "beam", "forte", "x", "y", "h_li", "quality", "tide_ocean", "dac", "geoid_h", "t"]
    P = pq.read_table(INT / "base_atl06.parquet", columns=cols,
                      filters=[("quality", "==", 0), ("t", ">=", 2019.0)]).to_pandas()
    ok = ((P.h_li.abs() < 1e4) & (P.tide_ocean.abs() < 100) & (P.dac.abs() < 10) & (P.geoid_h.abs() < 200)
          & np.isfinite(P.h_li) & np.isfinite(P.tide_ocean) & np.isfinite(P.dac) & np.isfinite(P.geoid_h))
    print(f"base de espessura: {len(P)} segmentos quality 0 desde 2019; preenchimento removido {(~ok).sum()}", flush=True)
    P = P[ok].copy()
    P["h"] = (P.h_li - P.tide_ocean - P.dac).astype(float)
    return P.drop(columns=["h_li", "quality", "tide_ocean", "dac"]).reset_index(drop=True)


def fac_series(xc, yc):
    """Séries FAC nos pontos: emendada IMAU→GEMB (principal) e só GEMB; tempo comum."""
    import xarray as xr
    _, _, t_i, fac_i, _ = nucleo.smb_e_firn(xc, yc)
    g = xr.open_dataset(caminhos.PROJECT / "data" / "auxiliares" / "gemb_fac_dominio.nc")
    gxx, gyy = np.meshgrid(g.x.values, g.y.values)
    A = g.total.values.reshape(len(g.time), -1)
    okg = np.isfinite(A).all(0)
    ig, wg = nucleo._idw(gxx.ravel()[okg], gyy.ravel()[okg], xc, yc)
    fg = (A[:, okg][:, ig] * wg[None]).sum(-1)
    t_g = g.time.values
    m_i = t_i <= T_FAC_IMAU
    depois = t_g > t_i[m_i][-1]
    t = np.r_[t_i[m_i], t_g[depois]]
    gi_fim = np.array([np.interp(t_i[m_i][-1], t_g, fg[:, k]) for k in range(fg.shape[1])])
    emend = np.r_[fac_i[m_i], fac_i[m_i][-1][None] + fg[depois] - gi_fim[None]]
    so_g = np.array([np.interp(t, t_g, fg[:, k]) for k in range(fg.shape[1])]).T
    return t, emend, so_g


def fac_no_tempo(P):
    ci = ((P.x - BOX[0]) // CEL).astype(int).to_numpy()
    cj = ((P.y - BOX[2]) // CEL).astype(int).to_numpy()
    chave = ci * 10_000 + cj
    u, inv = np.unique(chave, return_inverse=True)
    xc = BOX[0] + (u // 10_000 + 0.5) * CEL
    yc = BOX[2] + (u % 10_000 + 0.5) * CEL
    t_f, fe, fg = fac_series(xc, yc)
    ti = np.interp(P.t.values, t_f, np.arange(len(t_f)))         # constante fora (após 2025,96)
    k0 = np.floor(ti).astype(int)
    k1 = np.minimum(k0 + 1, len(t_f) - 1)
    w = ti - k0
    return (1 - w) * fe[k0, inv] + w * fe[k1, inv], (1 - w) * fg[k0, inv] + w * fg[k1, inv]


def refazer_d() -> int:
    """Linha composta: refaz d, a correção hidrostática e h_eq da base com a linha composta (guarda em d_ano a distância à linha do ano)."""
    usar_velocidade()
    P = pd.read_parquet(INT / "base_espessura_segmentos.parquet")
    if "d_ano" not in P:
        P["d_ano"] = P.d
    P["d"] = distancia_composta(P).astype("float32")
    P["corr"] = correcao_hidrostatica(P.d).astype("float32")
    P["h_eq"] = (P.fb - P.fac - P["corr"] / K).astype("float32")
    P.to_parquet(INT / "base_espessura_segmentos.parquet", index=False)
    dd = (P.d - P.d_ano).abs()
    ano = np.floor(P.t).astype(int)
    print(pd.DataFrame(dict(frac_dd_gt2=(dd > 2).groupby(ano).mean(), frac_dd_gt10=(dd > 10).groupby(ano).mean(),
                            frac_flut_antes=(P.d_ano >= 0).groupby(ano).mean(), frac_flut_depois=(P.d >= 0).groupby(ano).mean())).round(3))
    return 0


def main() -> int:
    import sys
    if "--refazer-d" in sys.argv:
        return refazer_d()
    usar_velocidade()
    P = carregar()
    P = P[(P.x >= BOX[0] - 5e3) & (P.x < BOX[1] + 5e3) & (P.y >= BOX[2] - 5e3) & (P.y < BOX[3] + 5e3)]
    P = classificar(P.reset_index(drop=True), [PRINCIPAL])
    G = celulas(P)
    G.to_parquet(INT / "base_espessura_celulas.parquet", index=False)
    P = P[P["coe_F15_L3"] & (P.x >= BOX[0]) & (P.x < BOX[1]) & (P.y >= BOX[2]) & (P.y < BOX[3])]
    P = P.drop(columns=["coe_F15_L3"]).reset_index(drop=True)
    print(f"  coerentes na caixa: {len(P)}; ciclos {P.cycle.min()}–{P.cycle.max()}", flush=True)
    tt = P.t.values
    P["t"] = np.clip(tt, 2019.0, 2025.999)
    P["d"] = distancia_por_ano(P)
    P["t"] = tt
    P["fac"], P["fac_g"] = fac_no_tempo(P)
    P["corr"] = correcao_hidrostatica(P.d)
    P["h_eq"] = P.fb - P.fac - P["corr"] / K
    for c_ in ("x", "y", "h", "fb", "fac", "fac_g", "corr", "h_eq", "d", "geoid_h"):
        P[c_] = P[c_].astype("float32") if c_ not in ("x", "y") else P[c_]
    P.to_parquet(INT / "base_espessura_segmentos.parquet", index=False)
    # ---------------- conferência 1: consistência com a base de segmentos em 2019,0–2023,99
    A = pd.read_parquet(INT / "segmentos_espessura.parquet", columns=["rgt", "cycle", "beam", "t", "fb", "h_eq", "fac", "x19", "y19"])
    B = P[P.t < 2024.0][["rgt", "cycle", "beam", "t", "fb", "h_eq", "fac", "x", "y"]]
    na = A.groupby(["rgt", "cycle", "beam"]).size().rename("n4")
    nb = B.groupby(["rgt", "cycle", "beam"]).size().rename("n10")
    N = pd.concat([na, nb], axis=1).fillna(0)
    N["dif"] = (N.n10 - N.n4).abs() / N[["n4", "n10"]].max(axis=1)
    M = A.merge(B, on=["rgt", "cycle", "beam", "t"], suffixes=("_4", "_10"))
    out = dict(passes=len(N), frac_passes_dif_le_2pct=float((N.dif <= 0.02).mean()), n4=len(A), n10_ate2024=len(B),
               casados=len(M), mediana_abs_dfb=float((M.fb_4 - M.fb_10).abs().median()),
               mediana_abs_dfac=float((M.fac_4 - M.fac_10).abs().median()),
               mediana_abs_dheq=float((M.h_eq_4 - M.h_eq_10).abs().median()))
    out["consistencia_passa"] = out["frac_passes_dif_le_2pct"] >= 0.95 and out["mediana_abs_dfb"] < 0.05
    # ---------------- conferência 2: deslocamento das posições de 2019 (velocidade 2019–22 → 2019–25)
    S = M.sample(min(300_000, len(M)), random_state=0)
    vel = nucleo.Velocidade("linear")
    x19, y19 = advectar_em_blocos(S.x.values, S.y.values, S.t.values, 2019.0, vel)
    dsl = np.hypot(x19 - S.x19.values, y19 - S.y19.values)
    out.update(desloc_x19_mediana_m=float(np.median(dsl)), desloc_x19_p95_m=float(np.percentile(dsl, 95)))
    out["recalcular_travessia"] = out["desloc_x19_p95_m"] > 2000
    pd.Series(out).to_csv(TAB / "base_espessura_consistencia.csv", header=["valor"])
    print(pd.Series(out).to_string(), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
