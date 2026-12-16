"""Derretimento basal da língua por duas rotas independentes.

1. Curva m(d) = m_inf + A exp(-d/L) ajustada às células lagrangianas (total 2019-24, p1,
   p2; com e sem correção), sigma por jackknife em grupos de RGT.
2. Caixa de fluxo euleriana (do irmão, R_M = 5 km, H medido): M_b / (rho_i x área flutuante
   0 < d <= 5 km) por setor, contra a média lagrangiana no mesmo setor e faixa.

Entradas: <lingua_data>/interim/segmentos_espessura.parquet, mascara_coerente_celulas.parquet,
          origem_periodo_x21.parquet; recursos/caixa_porta_medida_resumo.csv;
          <project>/data/interim/caixa/geometria.nc
Saídas:   <lingua_data>/interim/metodos_alternativos_celulas_*.csv; outputs/tables/metodos_alternativos_curva.csv, metodos_alternativos_curva_delta.csv, metodos_alternativos_caixa.csv

Uso (da raiz do repositório):
    python analises/verificacao_independente/comparar_metodos_derretimento.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd
from scipy.optimize import least_squares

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
PER = dict(PERIODOS)
PER["total"] = dict(t0=2019.0, t1=2024.0, ciclos=[2, 3], anos=[2019, 2020, 2021, 2022])
G_JK = parametros("verificacao_independente", "comparar_metodos_derretimento")["G_JK"]


def celulas(per: str, corr: str, P0, regiao, GX, GY, t_s, smb_all) -> dict:
    """{g: células} com g = −1 (todas as RGT) e 0..4 (sem o grupo g). Cache em CSV."""
    fs = {g: INT / f"metodos_alternativos_celulas_{per}_{corr}_g{g}.csv" for g in range(-1, G_JK)}
    if all(f.is_file() for f in fs.values()):
        return {g: pd.read_csv(f) for g, f in fs.items()}
    cfg = PER[per]
    P = P0[(P0.t >= cfg["t0"]) & (P0.t < cfg["t1"])].reset_index(drop=True)
    P = posicoes(P, "p2" if per == "p2" else "p1")
    P = P[origem(P, cfg["ciclos"])].reset_index(drop=True)
    dv = divergencia(cfg["anos"])
    i = np.clip(((P.x - BOX[0]) // CEL).astype(int), 0, dv.shape[1] - 1)
    j = np.clip(((P.y - BOX[2]) // CEL).astype(int), 0, dv.shape[0] - 1)
    if corr == "sem":
        P["h_eq"] = P.fb - P.fac
    P["Hdivv_p"] = K * P.h_eq * dv[j, i]
    P["Hdivv_c"] = P["Hdivv_p"]
    ms = (t_s >= cfg["t0"]) & (t_s < cfg["t1"])
    smb_cel = dict(zip(zip(GX.ravel(), GY.ravel()), smb_all[ms].mean(0) / RHO_I))
    out = {}
    for g in range(-1, G_JK):
        Q = P if g < 0 else P[(P.rgt % G_JK != g).values].reset_index(drop=True)
        C = completar(ajustar_celulas(Q), smb_cel, regiao)
        C.to_csv(fs[g], index=False)
        out[g] = C
    print(f"  células {per} {corr}: {len(out[-1])}", flush=True)
    return out


def curva(C: pd.DataFrame):
    q = C[(C.regiao == "lingua") & (C.d >= 0) & np.isfinite(C.m_p)]
    d, m = q.d.values, q.m_p.values

    def res(p):
        return p[0] + p[1] * np.exp(-d / p[2]) - m
    r = least_squares(res, x0=[15.0, 60.0, 8.0], bounds=([-50, -300, 0.5], [100, 500, 100]), loss="soft_l1", f_scale=20.0)
    minf, A, L = r.x
    return dict(n=len(q), m_inf=minf, A=A, L=L, m0=minf + A,
                m_0_5=minf + A * L / 5.0 * (1 - np.exp(-5.0 / L)),
                m_0_20=minf + A * L / 20.0 * (1 - np.exp(-20.0 / L)))


def jk(vals):
    v = np.array(vals, float)
    return float(np.sqrt((G_JK - 1) / G_JK * ((v - v.mean()) ** 2).sum()))


def main() -> int:
    P0 = estagio_segmentos()
    G = pd.read_parquet(INT / "mascara_coerente_celulas.parquet").drop_duplicates(["i", "j"])
    regiao = {(a, b): ("teis" if te else ("lingua" if v >= 1000 else "lenta"))
              for a, b, v, te in zip(G.i, G.j, G.v, G.teis)}
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    GX, GY = np.meshgrid(gx, gy)
    t_s, smb_all, _, _, _ = nucleo.smb_e_firn(GX.ravel(), GY.ravel())

    linhas, cel = [], {}
    for per in ("total", "p1", "p2"):
        for corr in ("com", "sem"):
            Cs = celulas(per, corr, P0, regiao, GX, GY, t_s, smb_all)
            cel[(per, corr)] = Cs
            full = curva(Cs[-1])
            reps = [curva(Cs[g]) for g in range(G_JK)]
            # resíduo por faixa: média observada − média da curva nas mesmas células
            q = Cs[-1][(Cs[-1].regiao == "lingua") & (Cs[-1].d >= 0)]
            pred = full["m_inf"] + full["A"] * np.exp(-q.d / full["L"])
            res_faixa = {}
            for nome, (d0, d1) in FAIXAS.items():
                k = (q.d >= d0) & (q.d < d1)
                obs_r = [Cs[g][(Cs[g].regiao == "lingua") & (Cs[g].d >= d0) & (Cs[g].d < d1)].m_p.mean() for g in range(G_JK)]
                res_faixa[nome] = (q.m_p[k].mean() - pred[k].mean(), jk(obs_r))
            linha = dict(periodo=per, correcao=corr, **full)
            for p in ("m_inf", "A", "L", "m0", "m_0_5", "m_0_20"):
                linha[f"sig_{p}"] = jk([r[p] for r in reps])
            for nome, (rr, ss) in res_faixa.items():
                linha[f"res_{nome}"] = rr
                linha[f"sig_faixa_{nome}"] = ss
            linha["curva_valida"] = bool(linha["sig_L"] < linha["L"] and all(abs(rr) < ss for rr, ss in res_faixa.values()))
            linhas.append(linha)
    T = pd.DataFrame(linhas)
    T.to_csv(TAB / "metodos_alternativos_curva.csv", index=False)
    pd.set_option("display.width", 250)
    print(T[["periodo", "correcao", "n", "m0", "sig_m0", "L", "sig_L", "m_inf", "sig_m_inf", "m_0_5", "sig_m_0_5",
             "m_0_20", "sig_m_0_20", "curva_valida"]].round(1).to_string(index=False))

    D = []
    for corr in ("com", "sem"):
        a = T[(T.periodo == "p1") & (T.correcao == corr)].iloc[0]
        b = T[(T.periodo == "p2") & (T.correcao == corr)].iloc[0]
        for p in ("m0", "A", "m_0_5", "m_0_20", "L"):
            s = np.hypot(a[f"sig_{p}"], b[f"sig_{p}"])
            D.append(dict(correcao=corr, parametro=p, p1=a[p], p2=b[p], delta=b[p] - a[p], sig=s, z=(b[p] - a[p]) / s))
    D = pd.DataFrame(D)
    D.to_csv(TAB / "metodos_alternativos_curva_delta.csv", index=False)
    print(D.round(2).to_string(index=False))

    # ---- caixa euleriana por setor
    import xarray as xr
    g = xr.open_dataset(caminhos.PROJECT / "data" / "interim" / "caixa" / "geometria.nc")
    gelo = g.thw.values & (g.bm_mask.values != 0)
    du, st = g.d_uni.values, g.setor.values
    tr = np.isin(st, range(0, 8))
    Rb = pd.read_csv(caminhos.RECURSOS / "caixa_porta_medida_resumo.csv")
    Rb = Rb[Rb.cenario.str.contains("ICESat")].set_index("caixa")
    X, Y = np.meshgrid(g.x.values, g.y.values)
    from scipy.interpolate import NearestNDInterpolator
    ok = np.isfinite(du)
    ist = NearestNDInterpolator(np.c_[X[ok], Y[ok]], st[ok])
    linhas = []
    for nome, msk, caixa in (("tronco", tr, "RM5_tronco"), ("TEIS", ~tr, "RM5_TEIS")):
        area = float((gelo & msk & (du > 0) & (du <= 5e3)).sum() * 0.25)
        Mb, sM = Rb.loc[caixa, "M_b_central_viga"], Rb.loc[caixa, "sigma"]
        m_box = Mb * 1e12 / (RHO_I * area * 1e6)
        for corr in ("com", "sem"):
            C = cel[("total", corr)][-1]
            s_c = ist(C.xr.values, C.yr.values)
            sel = (np.isin(s_c, list(range(0, 8))) == (nome == "tronco")) & (C.d > 0) & (C.d <= 5)
            reps = []
            for gg in range(G_JK):
                Cg = cel[("total", corr)][gg]
                sg = ist(Cg.xr.values, Cg.yr.values)
                reps.append(Cg[(np.isin(sg, list(range(0, 8))) == (nome == "tronco")) & (Cg.d > 0) & (Cg.d <= 5)].m_p.mean())
            linhas.append(dict(setor=nome, correcao=corr, M_b_Gta=Mb, sig_M_b=sM, area_flut_km2=area, m_caixa=m_box,
                               sig_m_caixa=sM * 1e12 / (RHO_I * area * 1e6), n_cel_lagrangiano=int(sel.sum()),
                               area_lagrangiano_km2=float(sel.sum()), m_lagrangiano=C[sel].m_p.mean(), sig_m_lagrangiano=jk(reps),
                               massa_lagrangiano_Gta=C[sel].m_p.mean() * RHO_I * area * 1e6 / 1e12))
    Bx = pd.DataFrame(linhas)
    Bx["dif"] = Bx.m_caixa - Bx.m_lagrangiano
    Bx["concorda"] = Bx.dif.abs() < (Bx.sig_m_caixa + Bx.sig_m_lagrangiano)
    Bx.to_csv(TAB / "metodos_alternativos_caixa.csv", index=False)
    print(Bx.round(1).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
