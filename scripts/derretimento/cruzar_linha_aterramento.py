"""Derretimento lagrangiano incluindo as parcelas que cruzam a linha de aterramento em 2019-24.

Origem em gelo coerente flutuante, ou apoiado até 10 km a montante da linha de 2019; só os
segmentos flutuantes (d >= 0) entram no ajuste. Duração mínima do ajuste de 2 anos (principal) e de
1 ano (sensibilidade); com e sem a correção de espessura. sigma por jackknife em grupos de RGT. Faixas
finas de distância pela mediana de d da célula, por setor (tronco 0-7 / TEIS). O ajuste com
duração mínima está em derretimento_basal.derretimento.lagrangiano.ajuste_plano_duracao.

Entradas: <lingua_data>/interim/segmentos_espessura.parquet, mascara_coerente_celulas.parquet;
          <project>/data/interim/caixa/geometria.nc
Saídas:   <lingua_data>/interim/travessia_linha_segmentos.parquet, travessia_linha_celulas_*.csv; outputs/tables/travessia_linha_faixas.csv, travessia_linha_0a5km.csv

Uso (da raiz do repositório):
    python scripts/derretimento/cruzar_linha_aterramento.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.config import parametros
from derretimento_basal.constantes import K, RHO_I
from derretimento_basal.derretimento.lagrangiano import ajuste_plano_duracao
from derretimento_basal.derretimento.origem import origem_coerente
from derretimento_basal.espessura.segmentos import estagio_segmentos
from derretimento_basal.forcantes.velocidade import divergencia_grade
from derretimento_basal.geometria.dominio import BOX, CEL
from derretimento_basal.geometria.linha_aterramento import distancia_por_ano

INT, TAB = caminhos.INTERIM, caminhos.OUTT
PAR = parametros("derretimento", "cruzar_linha_aterramento")
G_JK = PAR["G_JK"]
FX = [tuple(f) for f in PAR["FX"]]        # faixas finas de distância (km)


def ajustar(P, span):
    from scipy.spatial import cKDTree
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    x, y, t, h = P.x19.values, P.y19.values, P.t.values, P.h_eq.values
    Hd, dd, st = P.Hdivv.values, P.d.values, P.setor.values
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
            f = ajuste_plano_duracao((x[idx] - xc) / 1e3, (y[idx] - yc) / 1e3, t[idx], h[idx], span)
            if f is None or f["se_a6"] > 0.5:
                continue
            k = idx[f["ok"]]
            out.append(dict(x19=xc, y19=yc, n=len(k), a6=f["a6"], Hdivv=np.nanmean(Hd[k]), d=np.median(dd[k]),
                            tronco=np.mean(st[k] < 8) >= 0.5, Hbar=K * np.mean(h[k]), t_span=np.ptp(t[k])))
    return pd.DataFrame(out)


def segmentos():
    f = INT / "travessia_linha_segmentos.parquet"
    if f.is_file():
        return pd.read_parquet(f)
    import xarray as xr
    from scipy.interpolate import NearestNDInterpolator
    P = estagio_segmentos()
    P = P[(P.t >= 2019.0) & (P.t < 2024.0) & (P.d >= 0)].reset_index(drop=True)
    # origem: coerente flutuante a montante (ciclos 2–3) OU apoiada a ≤ 10 km da linha de 2019
    coe = origem_coerente(P)
    d19 = distancia_por_ano(pd.DataFrame(dict(x=P.x19.values, y=P.y19.values, t=np.full(len(P), 2019.5))))
    apo = (d19 < 0) & (d19 >= -10)
    P = P[coe | apo].reset_index(drop=True)
    P["origem_apoiada"] = apo[coe | apo]
    g = xr.open_dataset(caminhos.PROJECT / "data" / "interim" / "caixa" / "geometria.nc")
    X, Y = np.meshgrid(g.x.values, g.y.values)
    ok = np.isfinite(g.d_uni.values)
    P["setor"] = NearestNDInterpolator(np.c_[X[ok], Y[ok]], g.setor.values[ok])(P.x.values, P.y.values)
    dv = divergencia_grade()
    i = np.clip(((P.x - BOX[0]) // CEL).astype(int), 0, dv.shape[1] - 1)
    j = np.clip(((P.y - BOX[2]) // CEL).astype(int), 0, dv.shape[0] - 1)
    P["divv"] = dv[j, i]
    P.to_parquet(f, index=False)
    print(f"travessia: {len(P)} segmentos flutuantes; origem apoiada {P.origem_apoiada.mean():.1%}", flush=True)
    return P


def jk(v):
    v = np.asarray(v, float)
    return float(np.sqrt((G_JK - 1) / G_JK * ((v - np.nanmean(v)) ** 2).sum())) if np.isfinite(v).all() else np.nan


def main() -> int:
    P0 = segmentos()
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    GX, GY = np.meshgrid(gx, gy)
    t_s, smb_all, _, _, _ = nucleo.smb_e_firn(GX.ravel(), GY.ravel())
    smb = dict(zip(zip(GX.ravel(), GY.ravel()), smb_all.mean(0) / RHO_I))
    linhas = []
    for span in (2.0, 1.0):
        for corr in ("com", "sem"):
            P = P0.copy()
            if corr == "sem":
                P["h_eq"] = P.fb - P.fac
            P["Hdivv"] = K * P.h_eq * P.divv
            Cs = {}
            for g in range(-1, G_JK):
                f = INT / f"travessia_linha_celulas_{span:.0f}a_{corr}_g{g}.csv"
                if f.is_file():
                    C = pd.read_csv(f)
                else:
                    Q = P if g < 0 else P[(P.rgt % G_JK != g).values]
                    C = ajustar(Q.reset_index(drop=True), span)
                    C["smb"] = [smb[(a, b)] for a, b in zip(C.x19, C.y19)]
                    C["m"] = C.smb - K * C.a6 - C.Hdivv
                    C.to_csv(f, index=False)
                Cs[g] = C
            print(f"  {span:.0f} a {corr}: {len(Cs[-1])} células", flush=True)
            for setor in ("tronco", "TEIS"):
                for d0, d1 in FX:
                    def sel(C):
                        return C[(C.tronco == (setor == "tronco")) & (C.d >= d0) & (C.d < d1)]
                    q = sel(Cs[-1])
                    reps = [sel(Cs[g]).m.mean() for g in range(G_JK)]
                    linhas.append(dict(duracao_min=span, correcao=corr, setor=setor, faixa=f"{d0}–{d1} km", d0=d0, d1=d1,
                                       n_cel=len(q), m=q.m.mean(), sig_jk=jk(reps), menos_DHDt=-K * q.a6.mean(),
                                       menos_Hdivv=-q.Hdivv.mean(), H=q.Hbar.median(), t_span=q.t_span.median()))
    F = pd.DataFrame(linhas)
    F["medida"] = (F.n_cel >= 10) & (F.sig_jk < 0.5 * F.m.abs())
    F.to_csv(TAB / "travessia_linha_faixas.csv", index=False)
    pd.set_option("display.width", 250)
    print(F.round(1).to_string(index=False))
    # 0–5 km ponderado por km de distância
    R = []
    for (span, corr, setor), q in F.groupby(["duracao_min", "correcao", "setor"]):
        q = q[q.d1 <= 5].dropna(subset=["m"])
        w = (q.d1 - q.d0).values
        m = np.sum(w * q.m) / w.sum() if len(q) else np.nan
        s = np.sqrt(np.sum((w * q.sig_jk) ** 2)) / w.sum() if len(q) else np.nan
        R.append(dict(duracao_min=span, correcao=corr, setor=setor, m_0_5=m, sig=s, faixas=len(q)))
    R = pd.DataFrame(R)
    R.to_csv(TAB / "travessia_linha_0a5km.csv", index=False)
    print(R.round(1).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
