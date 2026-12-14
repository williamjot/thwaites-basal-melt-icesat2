"""L10 - Ice-thickness base 2019.0-2026.72 from the ATL06 box (L06a).

Keeps quality 0 and the coherent-ice classification of L02 (F = 15 m, L = 3 km).
h = h_li - tide_ocean - dac; fb = h - geoid + 1.65; d = signed distance to the InSAR
grounding line of the year (2025 line used for 2026). Firn air content: IMAU to 2023.98,
then IMAU(2023.98) + GEMB anomaly, held constant after 2025.96; GEMB alone as sensitivity.
Hydrostatic correction of L03b applied at 0-5 km; h_eq = fb - FAC - corr/K.

Inputs:  <lingua_data>/interim/L6a_atl06.parquet, L2_celulas.parquet; FAC grids of the companion project
Outputs: <lingua_data>/interim/L10_segmentos.parquet, L10_celulas.parquet; results/tables/L10_consistencia.csv
Criteria: docs/preregistration.md, phase 3

Run (from the repository root):
    python workflow/preparo/montar_base_espessura.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402
from derretimento_basal.steps import load_step  # noqa: E402


L5 = load_step("L5")
L2, meng = L5.L2, L5.meng
K, BOX, CEL, INT, TAB = L5.K, L5.BOX, L5.CEL, L5.INT, L5.TAB
ANOS_VEL = list(range(2019, 2026))
T_FAC_IMAU = 2023.98


def vel_campos(anos=ANOS_VEL):
    """Como meng._vel_campos, mas com os anos pedidos (o arquivo do pai tem 2019–2025)."""
    import xarray as xr
    from scipy import ndimage as ndi
    v = xr.open_dataset(meng.VEL)
    v = v.sel(x=slice(meng.BOX[0] - 20e3, meng.BOX[1] + 20e3), y=slice(meng.BOX[2] - 20e3, meng.BOX[3] + 20e3))
    v = v.sel(time=v.time.dt.year.isin(anos))
    vx = v.vx.coarsen(x=4, y=4, boundary="trim").median()
    vy = v.vy.coarsen(x=4, y=4, boundary="trim").median()
    X, Y = vx.x.values, vx.y.values
    out = []
    for comp in (vx, vy):
        arr = comp.values.astype(float)
        for k in range(arr.shape[0]):
            a = arr[k]
            bad = ~np.isfinite(a)
            if bad.any():
                idx = ndi.distance_transform_edt(bad, return_distances=False, return_indices=True)
                arr[k] = a[tuple(idx)]
        out.append(arr)
    anos_c = v.time.dt.year.values + 0.5
    if Y[0] > Y[-1]:
        Y = Y[::-1]
        out = [a[:, ::-1, :] for a in out]
    return X, Y, out[0], out[1], anos_c


def usar_velocidade(anos=ANOS_VEL):
    """Troca o campo de velocidade do meng (advecção, sinal de d, divergência) pelo dos anos pedidos."""
    cache = {}

    def f():
        if "c" not in cache:
            cache["c"] = vel_campos(anos)
        return cache["c"]
    meng._vel_campos = f


def advectar(x, y, t, t_ref, vel, dt=0.1, bloco=400_000):
    """RK2 para trás de t até t_ref (t ≥ t_ref), em blocos para caber na memória."""
    X, Y = x.copy(), y.copy()
    for a in range(0, len(x), bloco):
        xs, ys, ts = X[a:a + bloco], Y[a:a + bloco], t[a:a + bloco].copy()
        for _ in range(200):
            passo = np.minimum(dt, ts - t_ref)
            m = passo > 1e-6
            if not m.any():
                break
            xm, ym, tm, pm = xs[m], ys[m], ts[m], passo[m]
            vx1, vy1 = vel(xm, ym, tm)
            xh, yh = xm - 0.5 * pm * vx1, ym - 0.5 * pm * vy1
            vx2, vy2 = vel(xh, yh, tm - 0.5 * pm)
            xs[m] = xm - pm * np.nan_to_num(vx2)
            ys[m] = ym - pm * np.nan_to_num(vy2)
            ts[m] = tm - pm
        X[a:a + bloco], Y[a:a + bloco] = xs, ys
    return X, Y


ANOS_GL = list(range(2016, 2026))
BUF_GL = 5000.0


def _grade_gl():
    from affine import Affine
    mg, GD = 20e3, L5.GRID_D
    B = (BOX[0] - mg, BOX[1] + mg, BOX[2] - mg, BOX[3] + mg)
    nx, ny = int((B[1] - B[0]) / GD), int((B[3] - B[2]) / GD)
    return B, nx, ny, Affine(GD, 0, B[0], 0, GD, B[2]), GD


def linhas_compostas():
    """Raster (100 m) da linha por ano: pixels do ano a + pixels dos anos vizinhos (ordem de |b − a|)
    a mais de 5 km da linha já montada (erro A10). Composição em raster: a vetorial estoura a memória."""
    import geopandas as gpd
    import rasterio.features as rf
    import shapely
    from scipy import ndimage as ndi
    fc = INT / "L10_linhas_compostas.npz"
    if fc.is_file():
        z = np.load(fc)
        return {int(k): z[k] for k in z.files}
    B, nx, ny, tr, GD = _grade_gl()
    gl = gpd.read_file(L5.L3.GL).to_crs(3031)
    gl["ano"] = pd.to_datetime(gl.Date_1).dt.year
    gl = gl[gl.intersects(shapely.box(B[0], B[2], B[1], B[3]))]
    por_ano = {}
    for a in ANOS_GL:
        g = gl[gl.ano == a]
        if not len(g):
            continue
        u = shapely.line_merge(g.geometry.union_all())
        partes = [p for p in getattr(u, "geoms", [u]) if p.length > 0 and not (p.is_closed and p.length < 50e3)]
        if partes:
            por_ano[a] = rf.rasterize(partes, out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool)
    out = {}
    for a in range(2019, 2026):
        comp = por_ano.get(a, np.zeros((ny, nx), bool)).copy()
        for b in sorted((b for b in por_ano if b != a), key=lambda b: (abs(b - a), b)):
            longe = ndi.distance_transform_edt(~comp) * GD > BUF_GL if comp.any() else np.ones_like(comp)
            comp |= por_ano[b] & longe
        out[a] = comp
    np.savez_compressed(fc, **{str(a): m for a, m in out.items()})
    return out


_LC = {}


def distancia_composta(P: pd.DataFrame) -> np.ndarray:
    """Como L5.distancia_por_ano, mas com a linha composta do ano (t fora de 2019–2025 vai ao ano mais próximo)."""
    from scipy import ndimage as ndi
    from scipy.interpolate import RegularGridInterpolator
    if "lc" not in _LC:
        _LC["lc"] = linhas_compostas()
    lc = _LC["lc"]
    B, nx, ny, tr, GD = _grade_gl()
    X, Y, VX, VY, _ = meng._vel_campos()
    ivx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)
    ivy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)
    out = np.full(len(P), np.nan)
    ano = np.clip(np.floor(P.t.values).astype(int), 2019, 2025)
    for a in np.unique(ano):
        dist, (ji, ii) = ndi.distance_transform_edt(~lc[a], return_indices=True)
        m = ano == a
        i = np.clip(((P.x.values[m] - B[0]) // GD).astype(int), 0, nx - 1)
        j = np.clip(((P.y.values[m] - B[2]) // GD).astype(int), 0, ny - 1)
        gx = B[0] + (ii[j, i] + 0.5) * GD
        gy = B[2] + (ji[j, i] + 0.5) * GD
        yx = np.c_[P.y.values[m], P.x.values[m]]
        s = np.sign((P.x.values[m] - gx) * ivx(yx) + (P.y.values[m] - gy) * ivy(yx))
        out[m] = s * dist[j, i] * GD / 1e3
        del dist, ji, ii
    return out


def usar_linha_composta():
    L5.distancia_por_ano = distancia_composta


def carregar() -> pd.DataFrame:
    import pyarrow.parquet as pq
    cols = ["rgt", "cycle", "beam", "forte", "x", "y", "h_li", "quality", "tide_ocean", "dac", "geoid_h", "t"]
    P = pq.read_table(INT / "L6a_atl06.parquet", columns=cols,
                      filters=[("quality", "==", 0), ("t", ">=", 2019.0)]).to_pandas()
    ok = ((P.h_li.abs() < 1e4) & (P.tide_ocean.abs() < 100) & (P.dac.abs() < 10) & (P.geoid_h.abs() < 200)
          & np.isfinite(P.h_li) & np.isfinite(P.tide_ocean) & np.isfinite(P.dac) & np.isfinite(P.geoid_h))
    print(f"L10: {len(P)} segmentos quality 0 desde 2019; preenchimento removido {(~ok).sum()}", flush=True)
    P = P[ok].copy()
    P["h"] = (P.h_li - P.tide_ocean - P.dac).astype(float)
    return P.drop(columns=["h_li", "quality", "tide_ocean", "dac"]).reset_index(drop=True)


def fac_series(xc, yc):
    """Séries FAC nos pontos: emendada IMAU→GEMB (principal) e só GEMB; tempo comum."""
    import xarray as xr
    _, _, t_i, fac_i, _ = meng.smb_e_firn(xc, yc)
    g = xr.open_dataset(paths.PROJECT / "data" / "auxiliares" / "gemb_fac_dominio.nc")
    gxx, gyy = np.meshgrid(g.x.values, g.y.values)
    A = g.total.values.reshape(len(g.time), -1)
    okg = np.isfinite(A).all(0)
    ig, wg = meng._idw(gxx.ravel()[okg], gyy.ravel()[okg], xc, yc)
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
    """Erro A10: refaz d, a correção do L3b e h_eq da base com a linha composta (guarda d antigo em d_ano)."""
    usar_velocidade()
    P = pd.read_parquet(INT / "L10_segmentos.parquet")
    if "d_ano" not in P:
        P["d_ano"] = P.d
    P["d"] = distancia_composta(P).astype("float32")
    c = pd.read_csv(TAB / "L3b_curva.csv")
    cb, cv = c.b.to_numpy(float), c["median"].to_numpy()
    sel = (cb > 0) & (cb < 5)
    P["corr"] = np.where((P.d >= 0) & (P.d <= 5), np.interp(P.d, cb[sel], cv[sel]), 0.0).astype("float32")
    P["h_eq"] = (P.fb - P.fac - P["corr"] / K).astype("float32")
    P.to_parquet(INT / "L10_segmentos.parquet", index=False)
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
    L2.CONFIGS = [(15.0, 3000.0)]
    P = L2.classificar(P.reset_index(drop=True))
    G = L2.celulas(P)
    G.to_parquet(INT / "L10_celulas.parquet", index=False)
    P = P[P["coe_F15_L3"] & (P.x >= BOX[0]) & (P.x < BOX[1]) & (P.y >= BOX[2]) & (P.y < BOX[3])]
    P = P.drop(columns=["coe_F15_L3"]).reset_index(drop=True)
    print(f"  coerentes na caixa: {len(P)}; ciclos {P.cycle.min()}–{P.cycle.max()}", flush=True)
    tt = P.t.values
    P["t"] = np.clip(tt, 2019.0, 2025.999)
    P["d"] = L5.distancia_por_ano(P)
    P["t"] = tt
    P["fac"], P["fac_g"] = fac_no_tempo(P)
    c = pd.read_csv(TAB / "L3b_curva.csv")
    cb, cv = c.b.to_numpy(float), c["median"].to_numpy()
    sel = (cb > 0) & (cb < 5)
    P["corr"] = np.where((P.d >= 0) & (P.d <= 5), np.interp(P.d, cb[sel], cv[sel]), 0.0)
    P["h_eq"] = P.fb - P.fac - P["corr"] / K
    for c_ in ("x", "y", "h", "fb", "fac", "fac_g", "corr", "h_eq", "d", "geoid_h"):
        P[c_] = P[c_].astype("float32") if c_ not in ("x", "y") else P[c_]
    P.to_parquet(INT / "L10_segmentos.parquet", index=False)
    # ---------------- L10-1: consistência com a L4 em 2019,0–2023,99
    A = pd.read_parquet(INT / "L4_segmentos.parquet", columns=["rgt", "cycle", "beam", "t", "fb", "h_eq", "fac", "x19", "y19"])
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
    out["L10_1_passa"] = out["frac_passes_dif_le_2pct"] >= 0.95 and out["mediana_abs_dfb"] < 0.05
    # ---------------- L10-2: deslocamento das posições de 2019 (velocidade 2019–22 → 2019–25)
    S = M.sample(min(300_000, len(M)), random_state=0)
    vel = meng.Velocidade("linear")
    x19, y19 = advectar(S.x.values, S.y.values, S.t.values, 2019.0, vel)
    dsl = np.hypot(x19 - S.x19.values, y19 - S.y19.values)
    out.update(desloc_x19_mediana_m=float(np.median(dsl)), desloc_x19_p95_m=float(np.percentile(dsl, 95)))
    out["L10_2_recalcular_L9"] = out["desloc_x19_p95_m"] > 2000
    pd.Series(out).to_csv(TAB / "L10_consistencia.csv", header=["valor"])
    print(pd.Series(out).to_string(), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
