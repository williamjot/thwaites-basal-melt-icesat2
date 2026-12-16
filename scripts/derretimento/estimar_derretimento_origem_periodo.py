"""Derretimento basal da língua com a origem das parcelas no início de cada período.

p1 = [2019,0; 2021,5) com origem 2019,0 (ciclos 2-3); p2 = [2021,5; 2024,0) com origem 2021,5
(ciclos 11-12). Segmentos coerentes advectados de volta até t0 (RK2, ITS_LIVE anual),
grade de 1 km / janela de 2 km em t0, ajuste de superfície sobre h_eq; <H div v> com a velocidade do
período e com o campo comum 2019-2022. Incerteza: jackknife por grupos de RGT (rgt mod G_JK).
Versões com e sem a correção de espessura. A advecção, a origem e o ajuste por célula
estão em derretimento_basal.derretimento (lagrangiano, origem).

Entradas: <lingua_data>/interim/segmentos_espessura.parquet, mascara_coerente_celulas.parquet
Saídas:   <lingua_data>/interim/origem_periodo_x21.parquet (cache da advecção), origem_periodo_celulas_<p>_<corr>.csv;
          outputs/tables/origem_periodo_faixas.csv, origem_periodo_delta.csv

Uso (da raiz do repositório):
    python scripts/derretimento/estimar_derretimento_origem_periodo.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.config import parametros
from derretimento_basal.constantes import K, RHO_I
from derretimento_basal.derretimento.lagrangiano import FAIXAS, PERIODOS, ajustar_celulas, completar, posicoes
from derretimento_basal.derretimento.origem import origem
from derretimento_basal.espessura.segmentos import estagio_segmentos
from derretimento_basal.forcantes.velocidade import divergencia
from derretimento_basal.geometria.dominio import BOX, CEL

INT, TAB = caminhos.INTERIM, caminhos.OUTT
G_JK = parametros("derretimento", "estimar_derretimento_origem_periodo")["G_JK"]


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
    P0 = estagio_segmentos()
    G = pd.read_parquet(INT / "mascara_coerente_celulas.parquet").drop_duplicates(["i", "j"])
    regiao = {(a, b): ("teis" if te else ("lingua" if v >= 1000 else "lenta"))
              for a, b, v, te in zip(G.i, G.j, G.v, G.teis)}
    dv_c = divergencia([2019, 2020, 2021, 2022])
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    GX, GY = np.meshgrid(gx, gy)
    t_s, smb_all, _, _, _ = nucleo.smb_e_firn(GX.ravel(), GY.ravel())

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
            C = completar(ajustar_celulas(Q), smb_cel, regiao)
            C.to_csv(INT / f"origem_periodo_celulas_{p}_{corr}.csv", index=False)
            F = faixas(C)
            reps = []
            for g in range(G_JK):
                Cg = completar(ajustar_celulas(Q[(Q.rgt % G_JK != g).values].reset_index(drop=True)), smb_cel, regiao)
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
    F.to_csv(TAB / "origem_periodo_faixas.csv", index=False)

    a = F[F.periodo == "p1"].drop(columns="periodo").set_index(["correcao", "divergencia", "regiao", "faixa"])
    b = F[F.periodo == "p2"].drop(columns="periodo").set_index(["correcao", "divergencia", "regiao", "faixa"])
    D = a.join(b, lsuffix="_p1", rsuffix="_p2").reset_index()
    D["delta"] = D.m_p2 - D.m_p1
    D["sig_delta"] = np.hypot(D.sig_jk_p1, D.sig_jk_p2)
    D["testavel"] = (D[["n_cel_p1", "n_cel_p2"]].min(axis=1) >= 15) & (D[["n_min_jk_p1", "n_min_jk_p2"]].min(axis=1) > 0) \
        & D.sig_delta.notna()
    D["z"] = D.delta / D.sig_delta
    D["detectavel_min"] = 2 * D.sig_delta
    D.to_csv(TAB / "origem_periodo_delta.csv", index=False)
    pd.set_option("display.width", 250)
    cols = ["correcao", "divergencia", "regiao", "faixa", "n_cel_p1", "n_cel_p2", "m_p1", "m_p2", "delta", "sig_delta",
            "z", "testavel", "fragil_p1", "fragil_p2"]
    print(D[cols].round(1).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
