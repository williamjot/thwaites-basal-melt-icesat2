"""Erro hidrostático restrito ao gelo coerente.

Usa o cache de avaliar_erro_hidrostatico e acrescenta: coerente = fb >= 15 m num trecho contínuo >= 3 km do mesmo voo
(buracos <= 300 m); dentro do polígono flutuante do MEaSUREs; d sem os anéis de ilha; pontos a
< 2 km de um anel fechado < 50 km (ilha de ancoragem) ficam de fora. A curva de calibração
(outputs/tables/erro_hidrostatico_coerente_curva.csv) é a correção usada a jusante (espessura.hidrostatica).

Entradas: <lingua_data>/interim/erro_hidrostatico_pontos.parquet
Saídas:   <lingua_data>/interim/erro_hidrostatico_coerente_pontos.parquet; outputs/tables/erro_hidrostatico_coerente_curva.csv, erro_hidrostatico_coerente_validacao.csv

Uso (da raiz do repositório):
    python scripts/erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.config import parametros
from derretimento_basal.espessura.hidrostatica import curva
from derretimento_basal.geometria.dominio import BOX
from derretimento_basal.geometria.linha_aterramento import GL_INSAR

INT, TAB = caminhos.INTERIM, caminhos.OUTT
PAR = parametros("erro_hidrostatico", "avaliar_erro_hidrostatico_coerente")
PASSO = PAR["PASSO"]             # m, passo dos pontos de avaliar_erro_hidrostatico
F_MIN, L_MIN, GAP_K = PAR["F_MIN"], PAR["L_MIN"], PAR["GAP_K"]   # GAP_K: buraco ≤ 300 m em passos de 100 m


def coerencia(R: pd.DataFrame) -> np.ndarray:
    out = np.zeros(len(R), bool)
    for _, q in R.groupby("voo"):
        q = q.sort_values("k")
        k = q.k.to_numpy()
        esp = (q.fb >= F_MIN).to_numpy()
        idx = np.where(esp)[0]
        if not len(idx):
            continue
        quebra = np.where(np.diff(k[idx]) > GAP_K)[0]
        for a, b in zip(np.r_[0, quebra + 1], np.r_[quebra, len(idx) - 1]):
            if (k[idx[b]] - k[idx[a]]) * PASSO >= L_MIN:
                out[q.index[idx[a:b + 1]]] = True
    return out


def linha_principal(R: pd.DataFrame):
    import geopandas as gpd
    import shapely
    from scipy.interpolate import RegularGridInterpolator
    gl = gpd.read_file(GL_INSAR).to_crs(3031)
    gl["ano"] = pd.to_datetime(gl.Date_1).dt.year
    B = BOX
    gl = gl[gl.intersects(shapely.box(B[0] - 20e3, B[2] - 20e3, B[1] + 20e3, B[3] + 20e3))]
    X, Y, VX, VY, _ = nucleo._vel_campos()
    ivx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)
    ivy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)
    d = np.full(len(R), np.nan)
    ilha = np.zeros(len(R), bool)
    anos_gl = np.array(sorted(gl.ano.unique()))
    for a in sorted(R.ano.unique()):
        ag = anos_gl[np.argmin(np.abs(anos_gl - a))]
        u = shapely.line_merge(gl[gl.ano == ag].geometry.union_all())
        partes = list(getattr(u, "geoms", [u]))
        # ilha de ancoragem = anel fechado pequeno; linha = todo o resto (as linhas de 2016–17 vêm picadas)
        anel = [g.is_closed and g.length < 50e3 for g in partes]
        prin = shapely.union_all([g for g, r in zip(partes, anel) if not r])
        ilhas = [g for g, r in zip(partes, anel) if r]
        resto = shapely.union_all(ilhas) if ilhas else None
        m = (R.ano == a).to_numpy()
        pts = shapely.points(R.x.values[m], R.y.values[m])
        c = shapely.get_coordinates(shapely.shortest_line(pts, prin)).reshape(-1, 2, 2)
        vec = c[:, 0] - c[:, 1]
        yx = np.c_[R.y.values[m], R.x.values[m]]
        d[m] = np.sign(vec[:, 0] * ivx(yx) + vec[:, 1] * ivy(yx)) * shapely.distance(pts, prin) / 1e3
        if resto is not None:
            ilha[m] = shapely.distance(pts, resto) < 2000.0
        print(f"  {a}: linha {ag}, {len(partes)} partes, {len(ilhas)} anéis de ilha, linha {prin.length/1e3:.0f} km", flush=True)
    return d, ilha


def main() -> int:
    import geopandas as gpd
    import shapely
    R = pd.read_parquet(INT / "erro_hidrostatico_pontos.parquet")
    R["coerente"] = coerencia(R)
    ib = gpd.read_file(nucleo.MEAS / "IceBoundaries_Antarctica_v02.shp").to_crs(3031)
    flut = ib[(ib.NAME == "Thwaites") & (ib.TYPE == "FL")].geometry.union_all()
    R["dentro"] = shapely.contains_xy(flut, R.x.values, R.y.values)
    R["d"], R["ilha"] = linha_principal(R)
    R.to_parquet(INT / "erro_hidrostatico_coerente_pontos.parquet", index=False)
    base = R[np.isfinite(R.dH) & np.isfinite(R.d) & (R.H_radar >= 100) & ~R.teis & (R.v >= 1000)]
    D = base[base.coerente & base.dentro & ~base.ilha]
    print(f"pontos: base {len(base)}, coerentes {base.coerente.sum()}, + flutuante {(base.coerente & base.dentro).sum()}, "
          f"+ sem ilha {len(D)}; voos {D.voo.nunique()}")
    cal, val = D[D.ano <= 2014], D[D.ano >= 2016]
    c = curva(cal)
    c.to_csv(TAB / "erro_hidrostatico_coerente_curva.csv")
    corr = np.interp(val.d, c.index.astype(float), c["median"].values)
    val = val.assign(err0=val.dH.abs(), err1=(val.dH - corr).abs())
    linhas = []
    for nome, (a0, a1) in {"0–5 km": (0, 5), "5–10 km": (5, 10), "10–20 km": (10, 20), "20–30 km": (20, 30)}.items():
        q = val[(val.d >= a0) & (val.d < a1)]
        pv = q.groupby("voo")[["err0", "err1", "dH"]].median()
        qc = cal[(cal.d >= a0) & (cal.d < a1)].groupby("voo").dH.median()
        linhas.append(dict(faixa=nome, n_voos_cal=len(qc), dH_cal_mediano=qc.median(), dH_cal_dp_voos=qc.std(),
                           n_voos_val=len(pv), n_pontos_val=len(q), erro_sem_corr=pv.err0.median(),
                           erro_com_corr=pv.err1.median(),
                           reducao=1 - pv.err1.median() / pv.err0.median() if len(pv) else np.nan,
                           dH_val_mediano=pv.dH.median()))
    V = pd.DataFrame(linhas)
    V["passa"] = V.reducao >= 0.30
    V.to_csv(TAB / "erro_hidrostatico_coerente_validacao.csv", index=False)
    pd.set_option("display.width", 220)
    print(c.round(1).T.to_string())
    print(V.round(2).to_string(index=False))
    pv = D.assign(r=D.H_hidro / D.H_radar).groupby("voo").agg(ano=("ano", "first"), n=("dH", "size"),
                                                              d=("d", "median"), dH=("dH", "median"), r=("r", "median"))
    print(pv.round(2).to_string())
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
