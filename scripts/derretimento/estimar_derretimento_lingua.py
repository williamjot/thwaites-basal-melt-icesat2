"""Espessura e derretimento basal lagrangiano da língua em gelo coerente.

Segmentos: h_eq = fb - FAC(t) - corr(d)/K por segmento coerente (F 15 m, L 3 km), d à linha InSAR do
mesmo ano (espessura.segmentos.estagio_segmentos, com cache). Derretimento: parcelas com posição de 2019 em
gelo coerente a montante (ciclos 2-3); grade de 1 km / janela de 2 km nas posições de 2019; o
ajuste de superfície por célula sobre h_eq dá DH/Dt = K a6; <H div v> na posição advectada; metades
de RGT (pares e ímpares) como conferência de amostra dividida.

Entradas: <lingua_data>/interim/mascara_coerente_celulas.parquet; outputs/tables/erro_hidrostatico_coerente_curva.csv
          <project>/data/interim/meng_twgt/pontos_x19.parquet
Saídas:   <lingua_data>/interim/segmentos_espessura.parquet (cache), derretimento_celulas_<rotulo>.csv;
          outputs/tables/derretimento_faixas_<rotulo>.csv

Uso (da raiz do repositório):
    python scripts/derretimento/estimar_derretimento_lingua.py [--periodo 2019.0,2024.0] [--rotulo total] [--sem-correcao]
"""
from __future__ import annotations

import argparse

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.constantes import K, RHO_I
from derretimento_basal.derretimento.lagrangiano import FAIXAS
from derretimento_basal.derretimento.origem import origem_coerente
from derretimento_basal.espessura.segmentos import estagio_segmentos
from derretimento_basal.forcantes.velocidade import divergencia_grade
from derretimento_basal.geometria.dominio import BOX, CEL

INT, TAB = caminhos.INTERIM, caminhos.OUTT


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
            f = nucleo.ajuste_plano((x19[idx] - xc) / 1e3, (y19[idx] - yc) / 1e3, t[idx], h[idx])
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
    ap.add_argument("--sem-correcao", action="store_true", help="sensibilidade: h_eq = fb − FAC (sem a curva de correção)")
    a = ap.parse_args()
    t0, t1 = (float(s) for s in a.periodo.split(","))
    P = estagio_segmentos()
    if a.sem_correcao:
        P["h_eq"] = P.fb - P.fac
    P = P[(P.t >= t0) & (P.t < t1)].copy()
    P = P[origem_coerente(P)].reset_index(drop=True)
    print(f"língua {a.rotulo}: {len(P)} segmentos válidos, {P.rgt.nunique()} RGT", flush=True)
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
    _, smb, _, _, _ = nucleo.smb_e_firn(C.x19.values, C.y19.values)
    C["smb"] = np.nanmean(smb, axis=0) / RHO_I
    C["DHDt"] = K * C.a6
    C["m"] = C.smb - C.DHDt - C.Hdivv
    for nome in ("par", "impar"):
        if f"m_{nome}" in C:
            C[f"m_{nome}"] = C[f"m_{nome}"] + C.smb
    C["sig_est"] = K * C.se_a6
    C["sig_H"] = 150.0 * C.divv.abs()
    C.to_csv(INT / f"derretimento_celulas_{a.rotulo}.csv", index=False)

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
    F.to_csv(TAB / f"derretimento_faixas_{a.rotulo}.csv", index=False)
    v = C.dropna(subset=["m_par", "m_impar"])
    pd.set_option("display.width", 250)
    print(F.round(2).to_string(index=False))
    print(f"total: {len(C)} células; média {C.m.mean():.2f}, mediana {C.m.median():.2f} m/a; "
          f"r metades RGT (células) {v.m_par.corr(v.m_impar):.2f} (n {len(v)})")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
