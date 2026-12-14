"""L04-L05 - Thickness and Lagrangian basal melt of the tongue in coherent ice.

L04: h_eq = fb - FAC(t) - corr(d)/K per coherent segment (F 15 m, L 3 km), d to the InSAR
line of the same year. L05: parcels with 2019 position in coherent ice upstream (cycles 2-3);
1-km grid / 2-km window on the 2019 positions; Meng et al. (2025) fit on h_eq gives
DH/Dt = K a6; <H div v> at the advected position; RGT halves as a split-sample check.

Outputs: <lingua_data>/interim/L4_segmentos.parquet (cache), L5_celulas_<label>.csv;
         results/tables/L5_faixas_<label>.csv
Criteria: docs/preregistration.md, L4-L5

Run (from the repository root):
    python workflow/derretimento/estimar_derretimento_lingua.py [--periodo 2019.0,2024.0] [--rotulo total]
"""
from __future__ import annotations

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402
from derretimento_basal.steps import load_step  # noqa: E402


L2 = load_step("L2")
L3 = load_step("L3")
meng = L3.meng
K, RHO_I = meng.K, meng.RHO_I
BOX, CEL = L2.BOX, 1000.0
INT, TAB = paths.INTERIM, paths.TABLES
GRID_D = 100.0                                    # m, grade da distância à linha
FAIXAS = {"0–5 km": (0, 5), "5–10 km": (5, 10), "10–20 km": (10, 20), "≥20 km": (20, 99)}


# ------------------------------------------------------------------ L4
def distancia_por_ano(P: pd.DataFrame) -> np.ndarray:
    """d (km, + a jusante) à linha InSAR do mesmo ano, por transformada de distância em 100 m."""
    import geopandas as gpd
    import rasterio.features as rf
    import shapely
    from affine import Affine
    from scipy import ndimage as ndi
    from scipy.interpolate import RegularGridInterpolator
    gl = gpd.read_file(L3.GL).to_crs(3031)
    gl["ano"] = pd.to_datetime(gl.Date_1).dt.year
    mg = 20e3
    B = (BOX[0] - mg, BOX[1] + mg, BOX[2] - mg, BOX[3] + mg)
    gl = gl[gl.intersects(shapely.box(B[0], B[2], B[1], B[3]))]
    nx, ny = int((B[1] - B[0]) / GRID_D), int((B[3] - B[2]) / GRID_D)
    tr = Affine(GRID_D, 0, B[0], 0, GRID_D, B[2])
    X, Y, VX, VY, _ = meng._vel_campos()
    ivx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)
    ivy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)
    out = np.full(len(P), np.nan)
    ano = np.floor(P.t.values).astype(int)
    for a in np.unique(ano):
        u = shapely.line_merge(gl[gl.ano == a].geometry.union_all())
        partes = [g for g in getattr(u, "geoms", [u]) if not (g.is_closed and g.length < 50e3)]
        px = rf.rasterize(partes, out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool)
        dist, (ji, ii) = ndi.distance_transform_edt(~px, return_indices=True)
        m = ano == a
        i = np.clip(((P.x.values[m] - B[0]) // GRID_D).astype(int), 0, nx - 1)
        j = np.clip(((P.y.values[m] - B[2]) // GRID_D).astype(int), 0, ny - 1)
        gx = B[0] + (ii[j, i] + 0.5) * GRID_D
        gy = B[2] + (ji[j, i] + 0.5) * GRID_D
        yx = np.c_[P.y.values[m], P.x.values[m]]
        s = np.sign((P.x.values[m] - gx) * ivx(yx) + (P.y.values[m] - gy) * ivy(yx))
        out[m] = s * dist[j, i] * GRID_D / 1e3
        print(f"  {a}: {m.sum()} segmentos; linha InSAR {a} ({len(partes)} partes)", flush=True)
    return out


def fac_no_tempo(P: pd.DataFrame) -> np.ndarray:
    ci = ((P.x - BOX[0]) // CEL).astype(int).to_numpy()
    cj = ((P.y - BOX[2]) // CEL).astype(int).to_numpy()
    chave = ci * 10_000 + cj
    u, inv = np.unique(chave, return_inverse=True)
    xc = BOX[0] + (u // 10_000 + 0.5) * CEL
    yc = BOX[2] + (u % 10_000 + 0.5) * CEL
    _, _, t_f, fac, _ = meng.smb_e_firn(xc, yc)
    ti = np.interp(P.t.values, t_f, np.arange(len(t_f)))
    k0 = np.floor(ti).astype(int)
    k1 = np.minimum(k0 + 1, len(t_f) - 1)
    w = ti - k0
    return (1 - w) * fac[k0, inv] + w * fac[k1, inv]


def estagio_L4() -> pd.DataFrame:
    f = INT / "L4_segmentos.parquet"
    if f.is_file():
        return pd.read_parquet(f)
    P = pd.read_parquet(paths.PROJECT / "data" / "interim" / "meng_twgt" / "pontos_x19.parquet")
    P = P[(P.x >= BOX[0]) & (P.x < BOX[1]) & (P.y >= BOX[2]) & (P.y < BOX[3])]
    print(f"L4: {len(P)} segmentos na caixa", flush=True)
    L2.CONFIGS = [(15.0, 3000.0)]
    P = L2.classificar(P)
    P = P[P["coe_F15_L3"]].drop(columns=["coe_F15_L3"]).reset_index(drop=True)
    print(f"  coerentes: {len(P)}", flush=True)
    P["d"] = distancia_por_ano(P)
    P["fac"] = fac_no_tempo(P)
    c = pd.read_csv(TAB / "L3b_curva.csv")
    cb, cv = c.b.to_numpy(float), c["median"].to_numpy()
    sel = (cb > 0) & (cb < 5)
    corr = np.where((P.d >= 0) & (P.d <= 5), np.interp(P.d, cb[sel], cv[sel]), 0.0)
    P["corr"] = corr
    P["h_eq"] = P.fb - P.fac - corr / K
    P.to_parquet(f, index=False)
    return P


# ------------------------------------------------------------------ L5
def origem_coerente(P: pd.DataFrame) -> np.ndarray:
    G = pd.read_parquet(INT / "L2_celulas.parquet")
    g = G[G.cycle.isin([2, 3]) & (G.lado == "montante") & (G.cls_F15_L3 == "coerente")]
    ok = set(zip(g.i, g.j))
    i = ((P.x19 - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((P.y19 - BOX[2]) // CEL).astype(int).to_numpy()
    return np.array([(a, b) in ok for a, b in zip(i, j)])


def divergencia_grade():
    from scipy.interpolate import RegularGridInterpolator
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    X, Y, VX, VY, _ = meng._vel_campos()
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GY.ravel(), GX.ravel()]
    vx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)(pts).reshape(GX.shape)
    vy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)(pts).reshape(GX.shape)
    return meng.div_plano(vx, vy, CEL)


def ajustar(P: pd.DataFrame, rot: str) -> pd.DataFrame:
    from scipy.spatial import cKDTree
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    tree = cKDTree(np.c_[P.x19.values, P.y19.values])
    x19, y19, t, h = P.x19.values, P.y19.values, P.t.values, P.h_eq.values
    Hdv, dv, dd = P.Hdivv.values, P.divv.values, P.d.values
    linhas = []
    for yc in gy:
        for xc in gx:
            idx = tree.query_ball_point([xc, yc], r=CEL * np.sqrt(2))
            if len(idx) < 30:
                continue
            idx = np.asarray(idx)
            idx = idx[(np.abs(x19[idx] - xc) <= CEL) & (np.abs(y19[idx] - yc) <= CEL)]
            if len(idx) < 30:
                continue
            f = meng.ajuste_plano((x19[idx] - xc) / 1e3, (y19[idx] - yc) / 1e3, t[idx], h[idx])
            if f is None or f["se_a6"] > 0.5:
                continue
            k = idx[f["ok"]]
            linhas.append(dict(x19=xc, y19=yc, n=len(k), a6=f["a6"], se_a6=f["se_a6"],
                               Hbar=K * np.mean(h[k]), Hdivv=np.nanmean(Hdv[k]), divv=np.nanmean(dv[k]),
                               d=np.median(dd[k])))
    C = pd.DataFrame(linhas)
    print(f"  {rot}: {len(C)} células", flush=True)
    return C


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--periodo", default="2019.0,2024.0")
    ap.add_argument("--rotulo", default="total")
    ap.add_argument("--sem-correcao", action="store_true", help="sensibilidade: h_eq = fb − FAC (sem a curva do L3b)")
    a = ap.parse_args()
    t0, t1 = (float(s) for s in a.periodo.split(","))
    P = estagio_L4()
    if a.sem_correcao:
        P["h_eq"] = P.fb - P.fac
    P = P[(P.t >= t0) & (P.t < t1)].copy()
    P = P[origem_coerente(P)].reset_index(drop=True)
    print(f"L5 {a.rotulo}: {len(P)} segmentos válidos, {P.rgt.nunique()} RGT", flush=True)
    dv = divergencia_grade()
    i = np.clip(((P.x - BOX[0]) // CEL).astype(int), 0, dv.shape[1] - 1)
    j = np.clip(((P.y - BOX[2]) // CEL).astype(int), 0, dv.shape[0] - 1)
    P["divv"] = dv[j, i]
    P["Hdivv"] = K * P.h_eq * P.divv
    C = ajustar(P, "completo")
    for nome, msk in (("par", P.rgt % 2 == 0), ("impar", P.rgt % 2 == 1)):
        M = ajustar(P[msk.values].reset_index(drop=True), nome)
        if len(M):
            M = M.assign(**{f"m_{nome}": -K * M.a6 - M.Hdivv})[["x19", "y19", f"m_{nome}"]]
            C = C.merge(M, on=["x19", "y19"], how="left")
    _, smb, _, _, _ = meng.smb_e_firn(C.x19.values, C.y19.values)
    C["smb"] = np.nanmean(smb, axis=0) / RHO_I
    C["DHDt"] = K * C.a6
    C["m"] = C.smb - C.DHDt - C.Hdivv
    for nome in ("par", "impar"):
        if f"m_{nome}" in C:
            C[f"m_{nome}"] = C[f"m_{nome}"] + C.smb
    C["sig_est"] = K * C.se_a6
    C["sig_H"] = 150.0 * C.divv.abs()
    C.to_csv(INT / f"L5_celulas_{a.rotulo}.csv", index=False)

    linhas = []
    for nome, (d0, d1) in FAIXAS.items():
        q = C[(C.d >= d0) & (C.d < d1)]
        v = q.dropna(subset=["m_par", "m_impar"]) if "m_impar" in q else q.iloc[:0]
        mp, mi = v.m_par.mean() if len(v) else np.nan, v.m_impar.mean() if len(v) else np.nan
        linhas.append(dict(faixa=nome, n_cel=len(q), m_media=q.m.mean(), m_mediana=q.m.median(),
                           smb=q.smb.mean(), menos_DHDt=-q.DHDt.mean(), menos_Hdivv=-q.Hdivv.mean(),
                           sig_est_media=np.sqrt((q.sig_est ** 2).sum()) / max(len(q), 1),
                           sig_H_media=q.sig_H.mean(), n_metades=len(v), m_par=mp, m_impar=mi,
                           sig_metades=abs(mp - mi) / np.sqrt(2) if len(v) else np.nan,
                           r_metades=v.m_par.corr(v.m_impar) if len(v) > 5 else np.nan))
    F = pd.DataFrame(linhas)
    F["fragil"] = (F.menos_DHDt * F.menos_Hdivv < 0) & (F.menos_DHDt.abs() > 20) & (F.menos_Hdivv.abs() > 20)
    F.to_csv(TAB / f"L5_faixas_{a.rotulo}.csv", index=False)
    v = C.dropna(subset=["m_par", "m_impar"])
    pd.set_option("display.width", 250)
    print(F.round(2).to_string(index=False))
    print(f"total: {len(C)} células; média {C.m.mean():.2f}, mediana {C.m.median():.2f} m/a; "
          f"r metades RGT (células) {v.m_par.corr(v.m_impar):.2f} (n {len(v)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
