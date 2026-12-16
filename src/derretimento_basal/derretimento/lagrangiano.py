"""Derretimento lagrangiano por célula: advecção das parcelas e ajuste de superfície na posição de origem.

m = SMB/rho_i - DH/Dt - <H div v>, com DH/Dt = K a6 do ajuste de plano dos
segmentos cuja posição na época de referência cai numa janela de 2 km em torno do centro da célula.

Quem usa:
  FAIXAS, PERIODOS                    estimar_derretimento_lingua, estimar_derretimento_origem_periodo,
                                      comparar_metodos_derretimento
  advectar, posicoes, ajustar_celulas, completar      estimar_derretimento_origem_periodo,
                                      comparar_metodos_derretimento
  advectar_em_blocos                  montar_base_espessura, estimar_derretimento_por_periodo
  ajuste_plano_duracao                cruzar_linha_aterramento, estimar_derretimento_por_periodo
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.constantes import K
from derretimento_basal.geometria.dominio import BOX, CEL

# faixas de distância à linha de aterramento (km, + a jusante)
FAIXAS = {"0–5 km": (0, 5), "5–10 km": (5, 10), "10–20 km": (10, 20), "≥20 km": (20, 99)}
# períodos da origem por período: origem na época t0 (ciclos da máscara coerente e anos da velocidade do período)
PERIODOS = {"p1": dict(t0=2019.0, t1=2021.5, ciclos=[2, 3], anos=[2019, 2020, 2021]),
            "p2": dict(t0=2021.5, t1=2024.0, ciclos=[11, 12], anos=[2021, 2022])}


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


def advectar_em_blocos(x, y, t, t_ref, vel, dt=0.1, bloco=400_000):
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


def posicoes(P: pd.DataFrame, p: str) -> pd.DataFrame:
    """Posição (xr, yr) na origem do período p: x19 da réplica para p1; advecção até 2021,5 para p2 (cache)."""
    if p == "p1":                                   # origem 2019,0 = x19 da réplica (mesmo esquema)
        return P.assign(xr=P.x19, yr=P.y19)
    f = caminhos.INTERIM / "origem_periodo_x21.parquet"
    if f.is_file():
        A = pd.read_parquet(f)
    else:
        print(f"  advectando {len(P)} segmentos até 2021,5", flush=True)
        xr, yr = advectar(P.x.values, P.y.values, P.t.values, PERIODOS[p]["t0"], nucleo.Velocidade("linear"))
        A = pd.DataFrame(dict(x=P.x.values, y=P.y.values, t=P.t.values, xr=xr, yr=yr))
        A.to_parquet(f, index=False)
    assert len(A) == len(P) and np.allclose(A.t.values, P.t.values)
    return P.assign(xr=A.xr.values, yr=A.yr.values)


def ajustar_celulas(P: pd.DataFrame) -> pd.DataFrame:
    """Ajuste de superfície por célula de 1 km na posição de origem (xr, yr), janela de 2 km, n >= 30, se(a6) <= 0,5."""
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
            f = nucleo.ajuste_plano((xr[idx] - xc) / 1e3, (yr[idx] - yc) / 1e3, t[idx], h[idx])
            if f is None or f["se_a6"] > 0.5:
                continue
            k = idx[f["ok"]]
            linhas.append(dict(xr=xc, yr=yc, n=len(k), a6=f["a6"], se_a6=f["se_a6"], Hbar=K * np.mean(h[k]),
                               Hdivv_p=np.nanmean(Hp[k]), Hdivv_c=np.nanmean(Hc[k]), d=np.median(dd[k])))
    return pd.DataFrame(linhas)


def completar(C: pd.DataFrame, smb_cel: dict, regiao: dict) -> pd.DataFrame:
    """Acrescenta SMB, região (língua, TEIS, lenta) e m com a divergência do período (m_p) e comum (m_c)."""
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


def ajuste_plano_duracao(dx, dy, t, h, span, n_min=30):
    """ajuste_plano com duração mínima `span` (anos)."""
    ok = np.ones(len(h), bool)
    X = np.c_[np.ones_like(dx), dx, dy, dx * dx, dy * dy, dx * dy, t - nucleo.T0]
    for _ in range(10):
        if ok.sum() < n_min or np.ptp(t[ok]) < span:
            return None
        b, *_ = np.linalg.lstsq(X[ok], h[ok], rcond=None)
        r = h - X @ b
        s = r[ok].std(ddof=7)
        novo = (np.abs(r) <= 15.0) & (np.abs(r) <= 3 * s)
        if (novo == ok).all():
            break
        ok = novo
    if ok.sum() < n_min:
        return None
    Xo = X[ok]
    s2 = (r[ok] ** 2).sum() / (ok.sum() - 7)
    try:
        cov = s2 * np.linalg.inv(Xo.T @ Xo)
    except np.linalg.LinAlgError:
        return None
    return dict(a6=b[6], se_a6=float(np.sqrt(cov[6, 6])), ok=ok)
