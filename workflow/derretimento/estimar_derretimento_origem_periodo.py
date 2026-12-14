"""L05c - Tongue basal melt with parcel origin at the start of each period.

p1 = [2019.0, 2021.5) with origin 2019.0 (cycles 2-3); p2 = [2021.5, 2024.0) with origin
2021.5 (cycles 11-12). Coherent L04 segments advected back to t0 (RK2, annual ITS_LIVE),
1-km grid / 2-km window at t0, Meng fit on h_eq; <H div v> with the period velocity and
with the common 2019-2022 field. Uncertainty: jackknife over RGT groups (rgt mod 5).
Versions with and without the L03b thickness correction.

Outputs: <lingua_data>/interim/L5c_x21.parquet (advection cache), L5c_celulas_<p>_<corr>.csv;
         results/tables/L5c_faixas.csv, L5c_delta.csv
Criteria: docs/preregistration.md, L5c

Run (from the repository root):
    python workflow/derretimento/estimar_derretimento_origem_periodo.py
"""
from __future__ import annotations

from pathlib import Path

import numpy as np
import pandas as pd
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal.steps import load_step  # noqa: E402


L5 = load_step("L5")
meng, K, RHO_I, BOX, CEL = L5.meng, L5.K, L5.RHO_I, L5.BOX, L5.CEL
INT, TAB = L5.INT, L5.TAB
PERIODOS = {"p1": dict(t0=2019.0, t1=2021.5, ciclos=[2, 3], anos=[2019, 2020, 2021]),
            "p2": dict(t0=2021.5, t1=2024.0, ciclos=[11, 12], anos=[2021, 2022])}
FAIXAS = L5.FAIXAS
G_JK = 5


def advectar(x, y, t, t_ref, vel, dt=0.1):
    """Para trás de t até t_ref (RK2), mesmo esquema de advectar_2019 da réplica."""
    x, y, t = x.copy(), y.copy(), t.copy()
    for _ in range(80):
        passo = np.minimum(dt, t - t_ref)
        m = passo > 1e-6
        if not m.any():
            break
        xm, ym, tm, pm = x[m], y[m], t[m], passo[m]
        vx1, vy1 = vel(xm, ym, tm)
        xh, yh = xm - 0.5 * pm * vx1, ym - 0.5 * pm * vy1
        vx2, vy2 = vel(xh, yh, tm - 0.5 * pm)
        x[m] = xm - pm * np.nan_to_num(vx2)
        y[m] = ym - pm * np.nan_to_num(vy2)
        t[m] = tm - pm
    return x, y


def posicoes(P: pd.DataFrame, p: str) -> pd.DataFrame:
    if p == "p1":                                   # origem 2019,0 = x19 da réplica (mesmo esquema)
        return P.assign(xr=P.x19, yr=P.y19)
    f = INT / "L5c_x21.parquet"
    if f.is_file():
        A = pd.read_parquet(f)
    else:
        print(f"  advectando {len(P)} segmentos até 2021,5", flush=True)
        xr, yr = advectar(P.x.values, P.y.values, P.t.values, PERIODOS[p]["t0"], meng.Velocidade("linear"))
        A = pd.DataFrame(dict(x=P.x.values, y=P.y.values, t=P.t.values, xr=xr, yr=yr))
        A.to_parquet(f, index=False)
    assert len(A) == len(P) and np.allclose(A.t.values, P.t.values)
    return P.assign(xr=A.xr.values, yr=A.yr.values)


def origem(P: pd.DataFrame, ciclos) -> np.ndarray:
    G = pd.read_parquet(INT / "L2_celulas.parquet")
    g = G[G.cycle.isin(ciclos) & (G.lado == "montante") & (G.cls_F15_L3 == "coerente")]
    ok = set(zip(g.i, g.j))
    i = ((P.xr - BOX[0]) // CEL).astype(int).to_numpy()
    j = ((P.yr - BOX[2]) // CEL).astype(int).to_numpy()
    return np.array([(a, b) in ok for a, b in zip(i, j)])


def divergencia(anos) -> np.ndarray:
    from scipy.interpolate import RegularGridInterpolator
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    X, Y, VX, VY, A = meng._vel_campos()
    k = np.isin(np.floor(A).astype(int), anos)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GY.ravel(), GX.ravel()]
    vx = RegularGridInterpolator((Y, X), VX[k].mean(0), bounds_error=False)(pts).reshape(GX.shape)
    vy = RegularGridInterpolator((Y, X), VY[k].mean(0), bounds_error=False)(pts).reshape(GX.shape)
    return meng.div_plano(vx, vy, CEL)


def ajustar(P: pd.DataFrame) -> pd.DataFrame:
    from scipy.spatial import cKDTree
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    xr, yr, t, h = P.xr.values, P.yr.values, P.t.values, P.h_eq.values
    Hp, Hc, dd = P.Hdivv_p.values, P.Hdivv_c.values, P.d.values
    tree = cKDTree(np.c_[xr, yr])
    linhas = []
    for yc in gy:
        for xc in gx:
            idx = tree.query_ball_point([xc, yc], r=CEL * np.sqrt(2))
            if len(idx) < 30:
                continue
            idx = np.asarray(idx)
            idx = idx[(np.abs(xr[idx] - xc) <= CEL) & (np.abs(yr[idx] - yc) <= CEL)]
            if len(idx) < 30:
                continue
            f = meng.ajuste_plano((xr[idx] - xc) / 1e3, (yr[idx] - yc) / 1e3, t[idx], h[idx])
            if f is None or f["se_a6"] > 0.5:
                continue
            k = idx[f["ok"]]
            linhas.append(dict(xr=xc, yr=yc, n=len(k), a6=f["a6"], se_a6=f["se_a6"], Hbar=K * np.mean(h[k]),
                               Hdivv_p=np.nanmean(Hp[k]), Hdivv_c=np.nanmean(Hc[k]), d=np.median(dd[k])))
    return pd.DataFrame(linhas)


def completar(C: pd.DataFrame, smb_cel: dict, regiao: dict) -> pd.DataFrame:
    if not len(C):
        return C
    C = C.copy()
    C["i"] = ((C.xr - BOX[0]) // CEL).astype(int)
    C["j"] = ((C.yr - BOX[2]) // CEL).astype(int)
    C["smb"] = [smb_cel[(a, b)] for a, b in zip(C.xr, C.yr)]
    C["regiao"] = [regiao.get((a, b), "fora") for a, b in zip(C.i, C.j)]
    C["DHDt"] = K * C.a6
    C["m_p"] = C.smb - C.DHDt - C.Hdivv_p
    C["m_c"] = C.smb - C.DHDt - C.Hdivv_c
    return C


def faixas(C: pd.DataFrame) -> dict:
    """{(região, faixa): (n, média m_p, média m_c, −DH/Dt, −Hdivv_p, −Hdivv_c)}"""
    out = {}
    for reg in ("lingua", "teis"):
        R = C[C.regiao == reg]
        grupos = dict(FAIXAS) if reg == "lingua" else {}
        grupos["toda (d ≥ 0)"] = (0, 99)
        for nome, (d0, d1) in grupos.items():
            q = R[(R.d >= d0) & (R.d < d1)]
            out[(reg, nome)] = (len(q), q.m_p.mean(), q.m_c.mean(), -q.DHDt.mean(), -q.Hdivv_p.mean(),
                                -q.Hdivv_c.mean())
    return out


def main() -> int:
    P0 = L5.estagio_L4()
    G = pd.read_parquet(INT / "L2_celulas.parquet").drop_duplicates(["i", "j"])
    regiao = {(a, b): ("teis" if te else ("lingua" if v >= 1000 else "lenta"))
              for a, b, v, te in zip(G.i, G.j, G.v, G.teis)}
    dv_c = divergencia([2019, 2020, 2021, 2022])
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    GX, GY = np.meshgrid(gx, gy)
    t_s, smb_all, _, _, _ = meng.smb_e_firn(GX.ravel(), GY.ravel())

    linhas = []
    for p, cfg in PERIODOS.items():
        P = P0[(P0.t >= cfg["t0"]) & (P0.t < cfg["t1"])].reset_index(drop=True)
        P = posicoes(P, p)
        P = P[origem(P, cfg["ciclos"])].reset_index(drop=True)
        print(f"{p}: {len(P)} segmentos de origem coerente, {P.rgt.nunique()} RGT", flush=True)
        dv_p = divergencia(cfg["anos"])
        i = np.clip(((P.x - BOX[0]) // CEL).astype(int), 0, dv_c.shape[1] - 1)
        j = np.clip(((P.y - BOX[2]) // CEL).astype(int), 0, dv_c.shape[0] - 1)
        P["divv_p"], P["divv_c"] = dv_p[j, i], dv_c[j, i]
        ms = (t_s >= cfg["t0"]) & (t_s < cfg["t1"])
        smb_cel = dict(zip(zip(GX.ravel(), GY.ravel()), smb_all[ms].mean(0) / RHO_I))
        for corr in ("com", "sem"):
            Q = P.copy()
            if corr == "sem":
                Q["h_eq"] = Q.fb - Q.fac
            Q["Hdivv_p"] = K * Q.h_eq * Q.divv_p
            Q["Hdivv_c"] = K * Q.h_eq * Q.divv_c
            C = completar(ajustar(Q), smb_cel, regiao)
            C.to_csv(INT / f"L5c_celulas_{p}_{corr}.csv", index=False)
            F = faixas(C)
            reps = []
            for g in range(G_JK):
                Cg = completar(ajustar(Q[(Q.rgt % G_JK != g).values].reset_index(drop=True)), smb_cel, regiao)
                reps.append(faixas(Cg))
            for chave, (n, mp, mc, dh, hp, hc) in F.items():
                for div, mval, hval, col in (("periodo", mp, hp, 1), ("comum", mc, hc, 2)):
                    th = np.array([r[chave][col] for r in reps])
                    nr = np.array([r[chave][0] for r in reps])
                    ok = np.isfinite(th).all()
                    sjk = np.sqrt((G_JK - 1) / G_JK * ((th - th.mean()) ** 2).sum()) if ok else np.nan
                    linhas.append(dict(periodo=p, correcao=corr, divergencia=div, regiao=chave[0], faixa=chave[1],
                                       n_cel=n, n_min_jk=int(nr.min()), m=mval, sig_jk=sjk, menos_DHDt=dh,
                                       menos_Hdivv=hval))
            print(f"  {p} {corr}: {len(C)} células; língua {int((C.regiao == 'lingua').sum())}", flush=True)
    F = pd.DataFrame(linhas)
    F["fragil"] = (F.menos_DHDt * F.menos_Hdivv < 0) & (F.menos_DHDt.abs() > 20) & (F.menos_Hdivv.abs() > 20)
    F.to_csv(TAB / "L5c_faixas.csv", index=False)

    a = F[F.periodo == "p1"].drop(columns="periodo").set_index(["correcao", "divergencia", "regiao", "faixa"])
    b = F[F.periodo == "p2"].drop(columns="periodo").set_index(["correcao", "divergencia", "regiao", "faixa"])
    D = a.join(b, lsuffix="_p1", rsuffix="_p2").reset_index()
    D["delta"] = D.m_p2 - D.m_p1
    D["sig_delta"] = np.hypot(D.sig_jk_p1, D.sig_jk_p2)
    D["testavel"] = (D[["n_cel_p1", "n_cel_p2"]].min(axis=1) >= 15) & (D[["n_min_jk_p1", "n_min_jk_p2"]].min(axis=1) > 0) \
        & D.sig_delta.notna()
    D["z"] = D.delta / D.sig_delta
    D["detectavel_min"] = 2 * D.sig_delta
    D.to_csv(TAB / "L5c_delta.csv", index=False)
    pd.set_option("display.width", 250)
    cols = ["correcao", "divergencia", "regiao", "faixa", "n_cel_p1", "n_cel_p2", "m_p1", "m_p2", "delta", "sig_delta",
            "z", "testavel", "fragil_p1", "fragil_p2"]
    print(D[cols].round(1).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
