"""L02 - Date-specific mask of coherent ice on the Thwaites tongue.

A segment is thick when freeboard fb = h - geoid + 1.65 m (h already without tide and DAC)
is >= F; a coherent stretch is a run of thick segments with gaps <= 300 m and length >= L.
Pass-level stretches are gridded per ICESat-2 cycle on 1-km cells: coherent (>= 80 % of
segments coherent), melange/water (< 20 %), mixed; no data below 20 segments. The mask is
checked against the IceLines calving fronts nearest in time.

Inputs:  ATL06 shelf store of the companion project; MEaSUREs boundaries; IceLines fronts
Outputs: <lingua_data>/interim/L2_celulas.parquet; results/tables/L2_conferencia.csv, L2_resumo.csv
Criteria: docs/preregistration.md, L2

Run (from the repository root):
    python workflow/preparo/mascarar_gelo_coerente.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402

PONTOS = paths.PROJECT / "data" / "interim" / "meng_twgt" / "pontos.parquet"
MEAS = paths.PROJECT / "data" / "auxiliares" / "measures_boundaries_v2"
FRENTES = paths.WORKSPACE / "data" / "calving_fronts.parquet"
INT = paths.INTERIM
TAB = paths.TABLES

MDT = -1.65
GAP = 300.0
CEL = 1000.0
N_MIN = 20
BOX = (-1625e3, -1495e3, -530e3, -435e3)
CONFIGS = [(15.0, 3000.0), (10.0, 3000.0), (20.0, 3000.0), (15.0, 2000.0), (15.0, 5000.0)]   # (F, L); 1ª = principal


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


def classificar(P: pd.DataFrame) -> pd.DataFrame:
    P = P.sort_values(["rgt", "cycle", "beam", "t"]).reset_index(drop=True)
    fb = (P.h - P.geoid_h - MDT).to_numpy()
    passe = (P.rgt.astype(np.int64) * 1000 + P.cycle.astype(np.int64) * 10 + P.beam.astype(np.int64)).to_numpy()
    x, y = P.x.to_numpy(), P.y.to_numpy()
    passo = np.r_[0.0, np.hypot(np.diff(x), np.diff(y))]
    novo = np.r_[True, passe[1:] != passe[:-1]]
    passo[novo] = 0.0
    d = np.cumsum(passo)
    lim = np.r_[np.where(novo)[0], len(P)]
    for F, L in CONFIGS:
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


def montante_por_ciclo(G: pd.DataFrame) -> pd.DataFrame:
    """Para cada ciclo: célula a montante (1) / a jusante (0) da frente IceLines mais próxima no tempo."""
    import geopandas as gpd
    import rasterio.features as rf
    import shapely
    from affine import Affine
    from scipy import ndimage as ndi
    nx, ny = int((BOX[1] - BOX[0]) / CEL), int((BOX[3] - BOX[2]) / CEL)
    tr = Affine(CEL, 0, BOX[0], 0, CEL, BOX[2])                       # linha j = y crescente
    ib = gpd.read_file(MEAS / "IceBoundaries_Antarctica_v02.shp").to_crs(3031)
    flut = rf.rasterize([ib[(ib.NAME == "Thwaites") & (ib.TYPE == "FL")].geometry.union_all()],
                        out_shape=(ny, nx), transform=tr).astype(bool)
    gl = gpd.read_file(MEAS / "GroundingLine_Antarctica_v02.shp").to_crs(3031)
    gl = gl[gl.intersects(shapely.box(BOX[0], BOX[2], BOX[1], BOX[3]))]
    gl_px = rf.rasterize([g.boundary if g.geom_type.endswith("Polygon") else g for g in gl.geometry],
                         out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool)
    toque = ndi.binary_dilation(gl_px, iterations=2)
    F = pd.read_parquet(FRENTES)
    F = F[F.shelf.str.startswith("Thwaites")]
    linhas = []
    for c, q in G.groupby("cycle"):
        tc = q.t.mean()
        geoms, datas = [], []
        for sh, f in F.groupby("shelf"):
            k = (f.epoch_year - tc).abs().idxmin()
            geoms.append(shapely.from_wkt(f.loc[k, "wkt"]))
            datas.append(f"{sh}:{f.loc[k, 'epoch_year']:.3f}")
        fr = ndi.binary_dilation(rf.rasterize(geoms, out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool))
        lab, _ = ndi.label(flut & ~fr)
        ids = np.unique(lab[toque & (lab > 0)])
        mont = np.isin(lab, ids[ids > 0])
        jus = flut & ~mont & ~fr
        linhas.append(pd.DataFrame(dict(cycle=c, i=q.i.values, j=q.j.values,
                                        lado=np.where(mont[q.j.values, q.i.values], "montante",
                                                      np.where(jus[q.j.values, q.i.values], "jusante", "fora")),
                                        frentes=";".join(datas))))
    return pd.concat(linhas)


def main() -> int:
    INT.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    P = pd.read_parquet(PONTOS)
    print(f"{len(P)} segmentos", flush=True)
    P = classificar(P)
    G = celulas(P)
    G = G.merge(montante_por_ciclo(G), on=["cycle", "i", "j"])
    G.to_parquet(INT / "L2_celulas.parquet", index=False)
    conf, res = [], []
    for F, L in CONFIGS:
        cl = f"cls_F{F:.0f}_L{L/1e3:.0f}"
        for c, q in G[G.lado != "fora"].groupby("cycle"):
            co = q[q[cl] == "coerente"]
            ju = q[q.lado == "jusante"]
            conf.append(dict(F=F, L=L, cycle=c, t=q.t.mean(), n_coerentes=len(co),
                             frac_coerentes_a_montante=(co.lado == "montante").mean() if len(co) else np.nan,
                             n_jusante=len(ju), frac_jusante_coerente=(ju[cl] == "coerente").mean() if len(ju) else np.nan,
                             area_coerente_montante_km2=int(((q.lado == "montante") & (q[cl] == "coerente")).sum())))
        C = pd.DataFrame([r for r in conf if r["F"] == F and r["L"] == L])
        res.append(dict(F=F, L=L, ciclos=len(C),
                        frac_coerentes_a_montante=C.frac_coerentes_a_montante.median(),
                        frac_jusante_coerente=C.frac_jusante_coerente.median(),
                        ciclos_passam=int(((C.frac_coerentes_a_montante >= 0.8) & (C.frac_jusante_coerente <= 0.2)).sum()),
                        area_coerente_med_km2=C.area_coerente_montante_km2.median()))
    pd.DataFrame(conf).to_csv(TAB / "L2_conferencia.csv", index=False)
    R = pd.DataFrame(res)
    R.to_csv(TAB / "L2_resumo.csv", index=False)
    pd.set_option("display.width", 200)
    print(R.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
