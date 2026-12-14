"""L11 - Lagrangian melt per period 2019-2026 and detectable change.

Base L10 (2019.0-2026.72; ITS_LIVE 2019-2025). Origin at the start of each period: grounded
(d < 0 up to 30 km, line of that year) or in a coherent cell connected to grounded ice.
Only floating segments in the Meng fit (n >= 30, duration >= 2 yr, sigma(a6) <= 0.5,
15 m / 3 sigma clip). m = SMB/rho_i - K a6 - <K h_eq div v>, div v from the period mean ("p")
and from 2019-25 ("f"). sigma by RGT-group jackknife, paired between periods.

Outputs: <lingua_data>/interim/L11_*; results/tables/L11_origem.csv, L11_faixas.csv, L11_delta.csv
Criteria: docs/preregistration.md, phase 3

Run (from the repository root):
    python workflow/derretimento/estimar_derretimento_por_periodo.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402
from derretimento_basal.steps import load_step  # noqa: E402


L10 = load_step("L10")
L9 = load_step("L9")
L5, meng = L10.L5, L10.meng
K, RHO_I, BOX, CEL, INT, TAB = L5.K, L5.RHO_I, L5.BOX, L5.CEL, L5.INT, L5.TAB
G_JK = 5
PER = {
    "p1": dict(t0=2019.0, t1=2021.5, div=[2019, 2020, 2021], span=2.0),
    "p2": dict(t0=2021.5, t1=2024.0, div=[2021, 2022, 2023], span=2.0),
    "p3": dict(t0=2024.0, t1=2026.73, div=[2024, 2025], span=2.0),
    "p3c": dict(t0=2024.0, t1=2025.96, div=[2024, 2025], span=1.5),
    "p12": dict(t0=2019.0, t1=2024.0, div=[2019, 2020, 2021, 2022, 2023], span=2.0),
    "total": dict(t0=2019.0, t1=2026.73, div=list(range(2019, 2026)), span=2.0),
}
FX = [(0, 1), (1, 2), (2, 3), (3, 5), (5, 8), (8, 12), (12, 20)]
AGR = [("0–3 km", 0, 3), ("3–8 km", 3, 8), ("8–20 km", 8, 20), ("0–20 km", 0, 20)]


def div_grade(anos):
    X, Y, VX, VY, _ = L10.vel_campos(anos)
    from scipy.interpolate import RegularGridInterpolator
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GY.ravel(), GX.ravel()]
    vx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)(pts).reshape(GX.shape)
    vy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)(pts).reshape(GX.shape)
    return meng.div_plano(vx, vy, CEL)


def smb_media(xc, yc, t0, t1):
    """SMB médio (m gelo/a) em [t0, t1): RACMO 2019–22, GEMB + viés (RACMO−GEMB 2019–22) depois; 2026 → 2025."""
    import xarray as xr
    t_s, smb_r, _, _, vies = meng.smb_e_firn(xc, yc)
    g = xr.open_dataset(meng.GEMB)
    gxx, gyy = np.meshgrid(g.x.values, g.y.values)
    A = g.accum_SMB.values.reshape(len(g.time), -1)
    okg = np.isfinite(A).all(0)
    ig, wg = meng._idw(gxx.ravel()[okg], gyy.ravel()[okg], xc, yc)
    acc = (A[:, okg][:, ig] * wg[None]).sum(-1)
    t_g = g.time.values
    tm = 0.5 * (t_g[1:] + t_g[:-1])
    smb_g = np.diff(acc, axis=0) / np.diff(t_g)[:, None] * RHO_I + vies[None]
    r = (t_s >= 2019.0) & (t_s < 2023.0)
    t_all = np.r_[t_s[r], tm[tm >= 2023.0]]
    s_all = np.r_[smb_r[r], smb_g[tm >= 2023.0]]
    m = (t_all >= t0) & (t_all < min(t1, 2026.0))
    return s_all[m].mean(0) / RHO_I


def celulas_ligadas(G, t_ref, ano_gl):
    """Máscara (j, i) de células coerentes ligadas ao gelo apoiado em t_ref (regra sem frente)."""
    from scipy import ndimage as ndi
    nx, ny = int((BOX[1] - BOX[0]) / CEL), int((BOX[3] - BOX[2]) / CEL)
    g = G[(G.t >= t_ref - 0.5) & (G.t < t_ref + 0.5)]
    a = g.assign(w=g.n * g.coe_F15_L3).groupby(["i", "j"]).agg(w=("w", "sum"), n=("n", "sum")).reset_index()
    fr = np.full((ny, nx), np.nan)
    a = a[(a.i >= 0) & (a.i < nx) & (a.j >= 0) & (a.j < ny)]
    fr[a.j, a.i] = a.w / a.n
    # células sem dado herdam a vizinha com dado até 3 km (trilhas espaçadas)
    sem = ~np.isfinite(fr)
    dist, (jj, ii) = ndi.distance_transform_edt(sem, return_indices=True)
    fr_f = np.where(sem & (dist <= 3), fr[jj, ii], fr)
    gx = BOX[0] + (np.arange(nx) + 0.5) * CEL
    gy = BOX[2] + (np.arange(ny) + 0.5) * CEL
    GX, GY = np.meshgrid(gx, gy)
    dgl = L5.distancia_por_ano(pd.DataFrame(dict(x=GX.ravel(), y=GY.ravel(), t=np.full(GX.size, ano_gl + 0.5)))).reshape(GX.shape)
    apo = dgl < 0
    coe = (fr_f >= 0.8) & (dgl >= 0)
    lab, _ = ndi.label(coe | apo, structure=np.ones((3, 3)))
    ok = np.unique(lab[apo & (lab > 0)])
    return np.isin(lab, ok[ok > 0]) & coe, fr_f


def celulas_icelines(t_ref, shape):
    """Regra do L2 (L11-0 reprovou a sem frente): célula coerente a montante da frente IceLines em algum ciclo
    a ±0,5 a de t_ref (como L5.origem_coerente). 'tem' marca as células que o L2 cobre (faltam as faixas A9)."""
    L2c = pd.read_parquet(INT / "L2_celulas.parquet", columns=["cycle", "t", "i", "j", "lado", "cls_F15_L3"])
    q = L2c[(L2c.t >= t_ref - 0.5) & (L2c.t < t_ref + 0.5)]
    q = q[(q.i >= 0) & (q.i < shape[1]) & (q.j >= 0) & (q.j < shape[0])]
    tem = np.zeros(shape, bool)
    ok = np.zeros(shape, bool)
    tem[q.j, q.i] = True
    g = q[(q.lado == "montante") & (q.cls_F15_L3 == "coerente")]
    ok[g.j, g.i] = True
    return tem, ok


def validar_regra(G):
    """L11-0: regra sem frente × regra IceLines do L2 (ciclos 2–3) nas células coerentes."""
    L2c = pd.read_parquet(INT / "L2_celulas.parquet")
    q = L2c[L2c.cycle.isin([2, 3])]
    q = q.groupby(["i", "j"]).agg(lado=("lado", lambda s: (s == "montante").mean()),
                                  coe=("cls_F15_L3", lambda s: (s == "coerente").mean())).reset_index()
    q = q[q.coe >= 0.5]
    lig, _ = celulas_ligadas(G, 2019.0, 2019)
    q["nova"] = lig[q.j, q.i]
    q["ice"] = q.lado >= 0.5
    conc = float((q.nova == q.ice).mean())
    print(f"L11-0: concordância regra nova × IceLines em {len(q)} células coerentes 2019: {conc:.1%} "
          f"(só nova {int((q.nova & ~q.ice).sum())}, só IceLines {int((~q.nova & q.ice).sum())})", flush=True)
    return conc, len(q)


def segmentos_periodo(nome, p, P, G, vel):
    f = INT / f"L11_seg_{nome}.parquet"
    if f.is_file():
        return pd.read_parquet(f)
    S = P[(P.t >= p["t0"]) & (P.t < p["t1"]) & (P.d >= 0)].reset_index(drop=True)
    S["xr"], S["yr"] = L10.advectar(S.x.values, S.y.values, S.t.values, p["t0"], vel)
    ano = int(np.floor(p["t0"]))
    dref = L5.distancia_por_ano(pd.DataFrame(dict(x=S.xr.values, y=S.yr.values, t=np.full(len(S), ano + 0.5))))
    lig, _ = celulas_ligadas(G, p["t0"], ano)
    tem, ok_ice = celulas_icelines(p["t0"], lig.shape)
    lig = np.where(tem, ok_ice, lig)                 # IceLines onde o L2 cobre; regra sem frente nas faixas A9
    i = ((S.xr - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((S.yr - BOX[2]) // CEL).astype(int).to_numpy()
    dentro = (i >= 0) & (i < lig.shape[1]) & (j >= 0) & (j < lig.shape[0])
    coe = np.zeros(len(S), bool)
    coe[dentro] = lig[j[dentro], i[dentro]]
    apo = (dref < 0) & (dref >= -30)
    S["origem_apoiada"] = apo
    S = S[apo | (coe & (dref >= 0))].reset_index(drop=True)
    S.to_parquet(f, index=False)
    print(f"  {nome}: {len(S)} segmentos flutuantes com origem válida; origem apoiada {S.origem_apoiada.mean():.1%}", flush=True)
    return S


def ajustar(S, span, hcol):
    from scipy.spatial import cKDTree
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    x, y, t, h = S.xr.values, S.yr.values, S.t.values, S[hcol].values.astype(float)
    dp, df, dd, st = S.divp.values, S.divf.values, S.d.values.astype(float), S.setor.values
    tree = cKDTree(np.c_[x, y])
    out = []
    for yc in gy:
        for xc in gx:
            idx = tree.query_ball_point([xc, yc], r=CEL * np.sqrt(2))
            if len(idx) < 30:
                continue
            idx = np.asarray(idx)
            idx = idx[(np.abs(x[idx] - xc) <= CEL) & (np.abs(y[idx] - yc) <= CEL)]
            if len(idx) < 30:
                continue
            fz = L9.ajuste((x[idx] - xc) / 1e3, (y[idx] - yc) / 1e3, t[idx], h[idx], span)
            if fz is None or fz["se_a6"] > 0.5:
                continue
            k = idx[fz["ok"]]
            out.append(dict(xr=xc, yr=yc, n=len(k), a6=fz["a6"], Hdivv_p=K * np.nanmean(h[k] * dp[k]),
                            Hdivv_f=K * np.nanmean(h[k] * df[k]), d=np.median(dd[k]),
                            tronco=np.mean(st[k] < 8) >= 0.5, Hbar=K * np.mean(h[k]), t_span=np.ptp(t[k])))
    return pd.DataFrame(out)


def jk(v):
    v = np.asarray(v, float)
    return float(np.sqrt((G_JK - 1) / G_JK * ((v - np.nanmean(v)) ** 2).sum())) if np.isfinite(v).all() else np.nan


def bandas(C, setor):
    """Médias por faixa fina e agregada; 0–5 km ponderado por km."""
    q = C[C.tronco == (setor == "tronco")]
    r = {}
    for d0, d1 in FX:
        s = q[(q.d >= d0) & (q.d < d1)]
        r[f"{d0}–{d1} km"] = (s.m.mean(), len(s))
    for nome, d0, d1 in AGR:
        s = q[(q.d >= d0) & (q.d < d1)]
        r[nome] = (s.m.mean(), len(s))
    w = np.array([d1 - d0 for d0, d1 in FX if d1 <= 5], float)
    v = np.array([r[f"{d0}–{d1} km"][0] for d0, d1 in FX if d1 <= 5])
    r["0–5 km pond."] = (np.sum(w * v) / w.sum() if np.isfinite(v).all() else np.nan,
                         sum(r[f"{d0}–{d1} km"][1] for d0, d1 in FX if d1 <= 5))
    return r


def main() -> int:
    L10.usar_velocidade()
    L10.usar_linha_composta()
    import xarray as xr
    from scipy.interpolate import NearestNDInterpolator
    P = pd.read_parquet(INT / "L10_segmentos.parquet",
                        columns=["x", "y", "t", "rgt", "cycle", "beam", "fb", "fac", "fac_g", "corr", "h_eq", "d"])
    G = pd.read_parquet(INT / "L10_celulas.parquet")
    conc, ncel = validar_regra(G)
    pd.DataFrame([dict(concordancia=conc, n_celulas=ncel, passa=conc >= 0.9)]).to_csv(TAB / "L11_origem.csv", index=False)
    vel = meng.Velocidade("linear")
    geo = xr.open_dataset(paths.PROJECT / "data" / "interim" / "caixa" / "geometria.nc")
    X, Y = np.meshgrid(geo.x.values, geo.y.values)
    okg = np.isfinite(geo.d_uni.values)
    nn_setor = NearestNDInterpolator(np.c_[X[okg], Y[okg]], geo.setor.values[okg])
    div_f = div_grade(list(range(2019, 2026)))
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    GX, GY = np.meshgrid(gx, gy)
    linhas, cel_por = [], {}
    for nome, p in PER.items():
        S = segmentos_periodo(nome, p, P, G, vel)
        S["setor"] = nn_setor(S.x.values, S.y.values)
        div_p = div_grade(p["div"])
        i = np.clip(((S.x - BOX[0]) // CEL).astype(int), 0, div_p.shape[1] - 1)
        j = np.clip(((S.y - BOX[2]) // CEL).astype(int), 0, div_p.shape[0] - 1)
        S["divp"], S["divf"] = div_p[j, i], div_f[j, i]
        S["h_sem"] = S.fb - S.fac
        S["h_facg"] = S.fb - S.fac_g - S["corr"] / K
        smb = dict(zip(zip(GX.ravel(), GY.ravel()), smb_media(GX.ravel(), GY.ravel(), p["t0"], p["t1"])))
        for var, hcol, grupos in (("com", "h_eq", range(-1, G_JK)), ("sem", "h_sem", range(-1, G_JK)), ("facg", "h_facg", [-1])):
            for g in grupos:
                f = INT / f"L11_cel_{nome}_{var}_g{g}.csv"
                if f.is_file():
                    C = pd.read_csv(f)
                else:
                    Q = S if g < 0 else S[(S.rgt % G_JK != g).values]
                    C = ajustar(Q.reset_index(drop=True), p["span"], hcol)
                    C["smb"] = [smb[(a, b)] for a, b in zip(C.xr, C.yr)]
                    C.to_csv(f, index=False)
                for dv in ("p", "f"):
                    D = C.assign(m=C.smb - K * C.a6 - C[f"Hdivv_{dv}"])
                    cel_por[(nome, var, dv, g)] = D
            print(f"  {nome} {var}: {len(cel_por[(nome, var, 'p', -1)])} células", flush=True)
    # ---------------- faixas
    for (nome, var, dv, g), C in cel_por.items():
        if g != -1:
            continue
        for setor in ("tronco", "TEIS"):
            b = bandas(C, setor)
            reps = {k: [] for k in b}
            if (nome, var, dv, 0) in cel_por:
                for gg in range(G_JK):
                    bg = bandas(cel_por[(nome, var, dv, gg)], setor)
                    for k in b:
                        reps[k].append(bg[k][0])
            for k, (m, n) in b.items():
                linhas.append(dict(periodo=nome, correcao=var, div=dv, setor=setor, faixa=k, n_cel=n, m=m,
                                   sig_jk=jk(reps[k]) if reps[k] else np.nan))
    F = pd.DataFrame(linhas)
    F["medida"] = (F.n_cel >= 10) & (F.sig_jk < 0.5 * F.m.abs())
    F.to_csv(TAB / "L11_faixas.csv", index=False)
    # ---------------- Δ entre períodos (pareado por grupo)
    D = []
    for a, b_ in (("p1", "p2"), ("p2", "p3"), ("p1", "p3")):
        for var in ("com", "sem"):
            for dv in ("p", "f"):
                for setor in ("tronco", "TEIS"):
                    ba, bb = bandas(cel_por[(a, var, dv, -1)], setor), bandas(cel_por[(b_, var, dv, -1)], setor)
                    reps = {k: [] for k in ba}
                    for gg in range(G_JK):
                        xa, xb = bandas(cel_por[(a, var, dv, gg)], setor), bandas(cel_por[(b_, var, dv, gg)], setor)
                        for k in ba:
                            reps[k].append(xb[k][0] - xa[k][0])
                    for k in ba:
                        dl, s = bb[k][0] - ba[k][0], jk(reps[k])
                        D.append(dict(par=f"{b_}−{a}", correcao=var, div=dv, setor=setor, faixa=k, m_a=ba[k][0],
                                      m_b=bb[k][0], n_a=ba[k][1], n_b=bb[k][1], delta=dl, sig_delta=s,
                                      lim_2sig=2 * s, z=dl / s if s else np.nan))
    D = pd.DataFrame(D)
    # robustez: sinal igual em com/sem e div p/f
    chave = ["par", "setor", "faixa"]
    sinal = D.groupby(chave).delta.agg(lambda v: np.all(v > 0) or np.all(v < 0)).rename("sinal_robusto")
    D = D.merge(sinal, on=chave)
    D["detectada"] = (D.z.abs() > 2) & D.sinal_robusto
    D.to_csv(TAB / "L11_delta.csv", index=False)
    pd.set_option("display.width", 250)
    print(F[(F.correcao == "com") & (F.div == "p")].round(1).to_string(index=False))
    print(D[(D.correcao == "com") & (D.div == "p")].round(1).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
