"""Caixa de fluxo euleriana da zona de aterramento: grade, alturas, curva gamma e balanço de massa.

Caixa de fluxo euleriana, a verificação independente do derretimento lagrangiano. Cópia,
sem alterar o corpo das funções, do que `dividir_caixa_fluxo.py` chama (`balanco` e as funções de que ele
depende), reunido num módulo só. Na origem as funções estavam em dois arquivos; como o `balanco`
lê as globais do módulo (`OUTT`, `SUF`, `CAIXAS_EXTRA`, `LIMITES`), o comportamento é o mesmo
quando `dividir_caixa_fluxo.py` as redefine neste módulo.

Origem (repositório irmão thwaites-dynamic-thinning, somente leitura):
    arquivo/experimentos/linha_aterramento/balancear_caixa_aterramento.py  (balanco, preencher,
        massa_caixa, fluxos e constantes)
    arquivo/experimentos/linha_aterramento/comum/caixa_aterramento.py      (_somas_gamma,
        gamma_curva, gamma_em, alturas, _campo_celula e constantes)
Commit do irmão de onde o código foi copiado: 2cfca43483d6a5d61841684f013c42366062c9cc

Mudanças em relação à origem (só estas):
  - `ROOT` e `PAI` vêm de `derretimento_basal.caminhos`;
  - `RHO_I` e `RHO_W` são literais (917,0 e 1027,0): a origem importa `RHO_I` e `RHO_W_CAIXA` de
    `thwaites_dyn.constantes`. O experimento usa rho_w = 1027 kg m-3, diferente dos 1028 do módulo
    do núcleo lagrangiano; os dois valores coexistem aqui, cada um no seu módulo;
  - em `balanco`, as duas importações de `thwaites_dyn.massa` apontam para os módulos copiados
    `massa_firn_gia` e `massa_entrada_saida` (única linha do corpo que difere; o hash AST
    normalizado dessas duas linhas bate com a origem, ver tests/hashes_ast_origem.csv).
Não foram copiadas `geometria`, `pontos` e `main`, que não são chamadas (`dividir_caixa_fluxo.py` lê `geometria.nc` e
`pontos.parquet` já gerados no irmão).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import xarray as xr

from derretimento_basal import caminhos as paths   # nome curto mantido: as constantes copiadas o usam

ROOT = paths.PROJECT          # no irmão: thwaites_dyn.caminhos.ROOT
PAI = paths.WORKSPACE         # no irmão: thwaites_dyn.caminhos.PAI (nesta caixa só entra em GL_INSAR, não copiado)
RHO_I = 917.0                 # thwaites_dyn.constantes.RHO_I
RHO_W = 1027.0                # thwaites_dyn.constantes.RHO_W_CAIXA (valor histórico do experimento)

AUX = ROOT / "data" / "auxiliares"
INT = ROOT / "data" / "interim" / "caixa"
OUTT = ROOT / "outputs" / "tables"
STORE = ROOT / "data" / "atl06_plataforma" / "granulos"
DELTA = 500.0
T_BM = 2015.0
FAIXA_M = 1_000.0
GAMMA_BIN_M = 500.0
ANOS = list(range(2019, 2027))          # alturas anuais (2026 = jan–set)
SETORES_TRONCO = range(0, 8)           # lon −108,6…−106,2: tronco rápido + TWGT (2,4–3 km/a nos
GRD = ROOT / "data" / "grade"
R_T = 10_000.0
R_MS = (3_000.0, 5_000.0, 8_000.0)
CONTROLE = (-19_000.0, -11_000.0)
ANOS_BAL = list(range(2019, 2026))      # balanço (GEMB e ITS_LIVE até 2025)
F_SMB_REL, F_FAC_REL = 0.10, 0.30
SIG_FB = float(np.sqrt(1.0 ** 2 + 3.0 ** 2 + 0.5 ** 2))
PORTA_MEDIDA = __import__("os").environ.get("CAIXA_PORTA_MEDIDA", "0") == "1"
SUF = "_portamedida" if PORTA_MEDIDA else ""
N_BOOT = int(__import__("os").environ.get("CAIXA_NBOOT", "60"))
CAIXAS_EXTRA = None       # função (g, gelo, setores_tronco_bool) -> {nome: máscara}
LIMITES = {}              # nome -> (d_min, d_max) em m


def _somas_gamma(df):
    """Anomalias dentro de (segmento, ano) com ≥ 2 passagens; somas PONDERADAS por (RGT, classe).

    Regressão robusta (Huber, IRLS por classe de d_Y). NÃO se corta |anomalia|: no flutuante a
    advecção de feições dá MAD ~2 m e d.p. ~7 m, e um corte na variável dependente atenua γ
    (|a| < 3 m dava 0,50; sem corte 0,82; Huber 0,88 — diagnóstico de 2026-12-06). Os pesos de
    Huber da solução central ficam fixos no bootstrap por RGT.
    """
    k = df.groupby(["seg", "ano"])
    n = k.hc.transform("size")
    a = (df.hc - k.hc.transform("mean"))[n >= 2]
    tc = (df["T"] - k["T"].transform("mean"))[n >= 2]
    s = df[n >= 2]
    t = pd.DataFrame({"rgt": s.rgt, "cl": np.floor(s.d_ano / GAMMA_BIN_M), "a": a, "T": tc}).dropna()
    t["cl"] = t.cl.astype(int)
    t["w"] = 1.0
    for _ in range(20):
        sw = t.assign(aT=t.w * t.a * t["T"], TT=t.w * t["T"] ** 2).groupby("cl")[["aT", "TT"]].sum()
        gam = (sw.aT / sw.TT).reindex(t.cl).to_numpy()
        r = t.a.to_numpy() - gam * t["T"].to_numpy()
        esc = pd.Series(np.abs(r)).groupby(t.cl.to_numpy()).transform("median").to_numpy() * 1.4826
        u = np.abs(r) / (1.345 * np.maximum(esc, 1e-3))
        t["w"] = np.where(u <= 1, 1.0, 1.0 / u)
    t["aT"] = t.w * t.a * t["T"]
    t["TT"] = t.w * t["T"] ** 2
    return t.groupby(["rgt", "cl"])[["aT", "TT"]].sum().reset_index()


def gamma_curva(S, pesos=None):
    if pesos is not None:
        S = S.assign(w=S.rgt.map(pesos).fillna(0.0))
        S = S.assign(aT=S.aT * S.w, TT=S.TT * S.w)
    c = S.groupby("cl")[["aT", "TT"]].sum()
    c = c[c.TT > 0.5]
    gam = (c.aT / c.TT)
    # suavização leve (3 classes) para k; a curva crua vai para a tabela
    return gam.sort_index()


def gamma_em(dist, gam):
    cl = (gam.index.values + 0.5) * GAMMA_BIN_M
    v = np.clip(gam.values, 0.0, 1.0)
    v = pd.Series(v).rolling(3, center=True, min_periods=1).median().values
    out = np.interp(dist, cl, v, left=v[0], right=v[-1])
    return np.where(np.isfinite(dist), out, np.nan)


def alturas(df, gam, pesos=None, n_iter=25):
    """c[celula, ano] por MQ alternado: média por (seg, ano) → a_seg + c_cel,ano; rejeição 3·MAD."""
    h = df.hc - gamma_em(df.d_ano.values, gam) * df["T"]
    cel = df.setor.astype(np.int64) * 1000 + np.floor(df.d_uni / FAIXA_M).astype(np.int64) + 100
    t = pd.DataFrame({"seg": df.seg, "ano": df.ano, "cel": cel, "h": h, "rgt": df.rgt})
    m = t.groupby(["seg", "ano"]).agg(h=("h", "median"), cel=("cel", "first"),
                                     rgt=("rgt", "first")).reset_index()
    w = np.ones(len(m)) if pesos is None else m.rgt.map(pesos).fillna(0.0).to_numpy()
    seg_i, segs = pd.factorize(m.seg)
    ca_i, cas = pd.factorize(m.cel.to_numpy(np.int64) * 10_000 + m.ano.to_numpy(np.int64))
    hv = m.h.to_numpy()
    a = np.bincount(seg_i, w * hv, len(segs)) / np.maximum(np.bincount(seg_i, w, len(segs)), 1e-9)
    c = np.zeros(len(cas))
    ok = w > 0
    for it in range(n_iter):
        r = hv - a[seg_i]
        c = np.bincount(ca_i, (w * ok) * r, len(cas)) / np.maximum(np.bincount(ca_i, w * ok, len(cas)), 1e-9)
        a = np.bincount(seg_i, (w * ok) * (hv - c[ca_i]), len(segs)) / np.maximum(
            np.bincount(seg_i, w * ok, len(segs)), 1e-9)
        if it in (8, 16):
            e = hv - a[seg_i] - c[ca_i]
            mad = 1.4826 * np.median(np.abs(e[ok]))
            ok = np.abs(e) <= 3 * max(mad, 0.05)
    nobs = np.bincount(ca_i, ((w > 0) & ok).astype(float), len(cas))
    nseg_por_seg = np.bincount(seg_i, minlength=len(segs))
    out = pd.DataFrame({"cel": cas // 10_000, "ano": cas % 10_000, "c": c, "n": nobs})
    # remove a média por célula (só diferenças entre anos importam)
    out["c"] = out.c - out.groupby("cel").c.transform("mean")
    return out, float(1.4826 * np.median(np.abs((hv - a[seg_i] - c[ca_i])[ok])))


def _campo_celula(g):
    cel = g.setor.values.astype(np.int64) * 1000 + np.floor(g.d_uni.values / FAIXA_M).astype(np.int64) + 100
    return cel


def preencher(c_tab, cels_caixa):
    """Tabela larga cel × ano; célula sem dado: interpola em d no setor, depois média do vizinho."""
    W = c_tab.pivot(index="cel", columns="ano", values="c").reindex(columns=ANOS)
    W = W[W.notna().sum(axis=1) >= 3]
    todas = pd.Index(sorted(set(cels_caixa)))
    F = W.reindex(todas)
    preench = F.isna().all(axis=1)
    setor = todas // 1000
    faixa = todas % 1000
    for s in np.unique(setor):
        idx = todas[setor == s]
        sub = F.loc[idx]
        fx = faixa[setor == s]
        for a in ANOS:
            v = sub[a].to_numpy(float)
            ok = np.isfinite(v)
            if ok.sum() >= 2:
                F.loc[idx, a] = np.where(ok, v, np.interp(fx, fx[ok], v[ok]))
    for cel in F.index[F.isna().any(axis=1)]:
        s, fx = cel // 1000, cel % 1000
        viz = [c for c in ((s - 1) * 1000 + fx, (s + 1) * 1000 + fx) if c in F.index]
        if viz:
            F.loc[cel] = F.loc[cel].fillna(F.loc[viz].mean())
    F = F.apply(lambda r: r.interpolate(limit_direction="both"), axis=1)
    return F, preench


def massa_caixa(g, caixa, F, gam_fun, fac, gia, aux):
    """M(ano) em Gt relativo, e k médio da caixa por ano."""
    cel = _campo_celula(g)[caixa]
    area = DELTA ** 2
    lin = []
    ia0 = 2018
    beta = {a: np.clip(gam_fun(g.d_ano.values[a - ia0][caixa]), 0, 1) for a in ANOS}
    for a in ANOS:
        b = beta[a]
        k = 1.0 / (1.0 - b * RHO_I / RHO_W)
        lin.append((a, k, b))
    Fv = F.reindex(cel)
    dM = {}
    for a0, a1 in zip(ANOS[:-1], ANOS[1:]):
        bm_ = 0.5 * (beta[a0] + beta[a1])
        k = 1.0 / (1.0 - bm_ * RHO_I / RHO_W)
        dh = Fv[a1].to_numpy() - Fv[a0].to_numpy()
        dfac = fac[a1] - fac[a0]
        dgia = gia * (a1 - a0)
        dH = k * (dh - dfac) - (1 - bm_) * dgia
        dM[(a0, a1)] = RHO_I * np.nansum(dH) * area / 1e12
    kmed = {a: float(np.mean(1.0 / (1.0 - beta[a] * RHO_I / RHO_W))) for a in ANOS}
    return dM, kmed


def fluxos(g, caixa, its, K, ano, H_face_fun):
    nx_, ny_ = g.sizes["x"], g.sizes["y"]
    q_tot, q_por = 0.0, {}
    x, y = g.x.values, g.y.values
    out = []
    for di, dj in ((0, 1), (0, -1), (1, 0), (-1, 0)):
        viz = np.zeros_like(caixa)
        sl_in = (slice(max(0, -di), ny_ - max(0, di)), slice(max(0, -dj), nx_ - max(0, dj)))
        sl_out = (slice(max(0, di), ny_ - max(0, -di)), slice(max(0, dj), nx_ - max(0, -dj)))
        viz[sl_in] = caixa[sl_out]
        f = caixa & ~viz
        f[[0, -1], :] = False
        f[:, [0, -1]] = False
        ii, jj = np.nonzero(f)
        xf = x[jj] + dj * DELTA / 2
        yf = y[ii] - di * DELTA / 2              # y decresce com i
        nxv, nyv = float(dj), float(-di)
        out.append(pd.DataFrame({"i": ii, "j": jj, "io": ii + di, "jo": jj + dj, "xf": xf,
                                 "yf": yf, "nx": nxv, "ny": nyv}))
    F = pd.concat(out, ignore_index=True)
    return F


def balanco(g, df):
    from derretimento_basal import massa_firn_gia as m08  # origem: from thwaites_dyn.massa import firn_gia as m08
    from derretimento_basal import massa_entrada_saida as m09  # origem: from thwaites_dyn.massa import entrada_saida as m09
    K, sK = m09.k_s1()
    # a > 15 km de qualquer linha da época, a distância à união vale (longe da faixa, γ ≈ 0 ou 1)
    df = df.assign(d_ano=df.d_ano.fillna(df.d_uni))
    print(f"{len(df):,} pontos; {df.rgt.nunique()} RGTs", flush=True)
    S = _somas_gamma(df)
    gam = gamma_curva(S)
    rgts = np.sort(df.rgt.unique())
    rng = np.random.default_rng(28)

    # ---- γ(d_Y) com bootstrap por RGT
    boots_g, boots_p = [], []
    for b in range(N_BOOT):
        cont = pd.Series(rng.choice(rgts, len(rgts))).value_counts()
        p = cont.to_dict()
        boots_p.append(p)
        boots_g.append(gamma_curva(S, p))
    G = pd.concat(boots_g, axis=1)
    tab_g = pd.DataFrame({"d_m": (gam.index + 0.5) * GAMMA_BIN_M, "gamma": gam.values,
                          "p16": G.reindex(gam.index).quantile(.16, axis=1).values,
                          "p84": G.reindex(gam.index).quantile(.84, axis=1).values,
                          "n_rgt": S[S.TT > 0].groupby("cl").rgt.nunique().reindex(gam.index).values,
                          "TT": S.groupby("cl").TT.sum().reindex(gam.index).values})
    tab_g.to_csv(OUTT / "caixa_gamma.csv", index=False)
    print(tab_g.round(2).to_string(), flush=True)
    # resposta a cada termo de maré no flutuante (d_Y > 5 km)
    k = df.groupby(["seg", "ano"])
    n = k.hc.transform("size")
    fl = (n >= 2) & (df.d_ano > 5_000)
    A = np.c_[[(df[c] - k[c].transform("mean"))[fl] for c in
               ("tide_ocean_p", "tide_equilibrium_p", "dac_p")]].T
    yv = (df.hc - k.hc.transform("mean"))[fl].to_numpy()
    okv = np.isfinite(yv) & np.isfinite(A).all(axis=1)
    A, yv = A[okv], yv[okv]
    w = np.ones(len(yv))
    for _ in range(20):
        coef = np.linalg.lstsq(A * w[:, None] ** .5, yv * w ** .5, rcond=None)[0]
        r = yv - A @ coef
        u = np.abs(r) / (1.345 * 1.4826 * np.median(np.abs(r)))
        w = np.where(u <= 1, 1.0, 1.0 / u)
    print(f"flutuante d_Y > 5 km: resposta tide_ocean {coef[0]:.2f}, tide_equilibrium {coef[1]:.2f}, "
          f"dac {coef[2]:.2f} (n = {okv.sum():,})", flush=True)

    # ---- alturas por célula e ano
    c_tab, mad = alturas(df, gam)
    print(f"resíduo (MAD) do ajuste de alturas: {mad:.2f} m", flush=True)

    gelo = g.thw.values & (g.bm_mask.values != 0)          # oceano do BedMachine fica fora
    caixas = {f"principal_RM{int(r / 1e3)}": (gelo & (g.d_uni.values >= -R_T)
                                              & (g.d_uni.values <= r)) for r in R_MS}
    sl = np.isin(g.setor.values, list(SETORES_TRONCO))
    rm5 = gelo & (g.d_uni.values >= -R_T) & (g.d_uni.values <= 5_000.0)
    caixas["RM5_tronco"] = rm5 & sl
    caixas["RM5_TEIS"] = rm5 & ~sl
    caixas["controle"] = (gelo & (g.bm_mask.values == 2) & (g.d_uni.values >= CONTROLE[0])
                          & (g.d_uni.values <= CONTROLE[1]))
    if CAIXAS_EXTRA is not None:
        caixas = CAIXAS_EXTRA(g, gelo, sl)
    cel_all = _campo_celula(g)
    X, Y = np.meshgrid(g.x.values, g.y.values)

    its = xr.open_dataset(AUX / "itslive_anual_480m.nc").load()
    smb = xr.open_dataset(AUX / "gemb_smb_dominio.nc").load()
    ts = smb.time.values.astype(float)
    tot = smb["total"].values
    dhdt06 = xr.open_dataset(GRD / "dhdt_1000m.nc").dhdt.interp(
        x=g.x, y=g.y, method="nearest").values

    def acum(tt):
        i = np.clip(np.searchsorted(ts, tt) - 1, 0, len(ts) - 2)
        f = (tt - ts[i]) / (ts[i + 1] - ts[i])
        return (1 - f) * tot[i] + f * tot[i + 1]

    # ---- termos que não dependem das alturas: calculados uma vez por caixa
    prep = {}
    for nome, cx in caixas.items():
        xs, ys = X[cx], Y[cx]
        fac_c, _ = m08.fac_nas_celulas(xs, ys, [a_ + 0.5 for a_ in ANOS], ANOS[0] + 0.5)
        gia_h, _ = m08.gia_nas_celulas(xs, ys)
        Fc = fluxos(g, cx, its, K, None, None)
        ii, jj, io, jo = Fc.i.values, Fc.j.values, Fc.io.values, Fc.jo.values
        d_out = g.d_uni.values[io, jo]
        thw_out = g.thw.values[io, jo]
        lo, hi = LIMITES.get(nome) or (CONTROLE if nome == "controle" else (-R_T, float(nome.split("RM")[1][0]) * 1e3))
        oce_out = g.bm_mask.values[io, jo] == 0
        tipo = np.where(oce_out, "mar", np.where(~thw_out, "lateral", np.where(
            d_out < lo, "terra", np.where(d_out > hi, "mar", "lateral"))))
        U = {}
        for ano in ANOS_BAL:
            vx = m09._bil(its.x.values, its.y.values, its.vx.sel(ano=ano).values.astype(float), Fc.xf.values, Fc.yf.values)
            vy = m09._bil(its.x.values, its.y.values, its.vy.sel(ano=ano).values.astype(float), Fc.xf.values, Fc.yf.values)
            ve = m09._bil(its.x.values, its.y.values, its.v_error.sel(ano=ano).values.astype(float), Fc.xf.values, Fc.yf.values)
            un = (vx * Fc.nx.values + vy * Fc.ny.values) * K
            dS = acum(ano + 1.0) - acum(float(ano))
            smb_ano = float(RHO_I * np.nansum(m09._bil(smb.x.values, smb.y.values, dS, xs, ys))
                            * DELTA ** 2 / 1e12)
            U[ano] = (un, ve, smb_ano)
        # 28c: espessura da porta de mar medida pelo ICESat-2 (ΔH por grupo e porta) — opcional
        dHf = np.zeros(len(ii))
        sH_mar = np.where(g.bm_mask.values[ii, jj] == 3, (RHO_W / (RHO_W - RHO_I)) * SIG_FB,
                          g.errbed.values[ii, jj])
        if PORTA_MEDIDA and nome != "controle" and "RM" in nome:
            Rt = pd.read_csv(OUTT / "porta_mar_dH.csv")
            rm = float(nome.split("RM")[1][0]) * 1e3
            grupo_f = np.where(np.isin(g.setor.values[ii, jj], list(SETORES_TRONCO)), "tronco", "TEIS")
            alvo = (tipo == "mar") & (g.bm_mask.values[ii, jj] == 3)
            for grp in ("tronco", "TEIS"):
                r = Rt[(Rt.R_M == rm) & (Rt.grupo == grp)]
                if r.empty or not bool(r.criterio2.iloc[0]):
                    continue
                sel = alvo & (grupo_f == grp)
                dHf[sel] = float(r.dH.iloc[0])
                sH_mar = np.where(sel, float(r.sigma_total.iloc[0]), sH_mar)
        prep[nome] = dict(dHf=dHf, fac={a_: np.nan_to_num(fac_c[k_]) for k_, a_ in enumerate(ANOS)},
                          gia=np.nan_to_num(gia_h) / 1e3, ii=ii, jj=jj, tipo=tipo,
                          H0=g.H_bm.values[ii, jj],
                          sH=sH_mar,
                          flut=g.bm_mask.values[ii, jj] == 3, dh06=np.nan_to_num(dhdt06[ii, jj]),
                          U=U, cel=np.unique(cel_all[cx]),
                          area_cel=pd.Series(cel_all[cx]).value_counts(),
                          area_km2=float(cx.sum() * DELTA ** 2 / 1e6))
        print(f"  {nome}: {prep[nome]['area_km2']:.0f} km², faces "
              f"{pd.Series(tipo).value_counts().to_dict()}", flush=True)

    def avaliar(gam_b, c_b, pesos_tag="central"):
        gf = lambda d: gamma_em(d, gam_b)
        res = []
        for nome, cx in caixas.items():
            P = prep[nome]
            F, preench = preencher(c_b, P["cel"])
            frac_pre = float(P["area_cel"].reindex(F.index[preench]).sum() / P["area_cel"].sum())
            dM, kmed = massa_caixa(g, cx, F, gf, P["fac"], P["gia"], None)
            Fa = F.to_numpy(float)
            tA = np.array(ANOS, float)
            okr = np.isfinite(Fa).sum(axis=1) >= 3
            taxa = np.full(len(F), np.nan)
            taxa[okr] = np.polyfit(tA, np.nan_to_num(Fa[okr]).T, 1)[0]
            taxa_cel = pd.Series(taxa, index=F.index)
            tx = taxa_cel.reindex(cel_all[P["ii"], P["jj"]]).to_numpy()
            dh_rate = np.where(P["flut"], (RHO_W / (RHO_W - RHO_I)) * np.nan_to_num(tx), P["dh06"])
            for ano in ANOS_BAL:
                un, ve, smb_ano = P["U"][ano]
                falta = ~np.isfinite(un)
                un = np.nan_to_num(un)
                H = np.maximum(P["H0"] + dh_rate * (ano + 0.5 - T_BM) + P["dHf"], 0.0)
                q = RHO_I * H * un * DELTA / 1e12                 # saída positiva
                linha = dict(caixa=nome, ano=ano, boot=pesos_tag)
                for tp in ("terra", "mar", "lateral"):
                    s_ = P["tipo"] == tp
                    linha[f"saida_{tp}"] = float(q[s_].sum())
                    linha[f"sH_{tp}"] = float(RHO_I * np.nansum(np.abs(P["sH"][s_] * un[s_])) * DELTA / 1e12)
                    linha[f"su_{tp}"] = float(RHO_I * np.sqrt(np.nansum((H[s_] * np.nan_to_num(ve[s_])) ** 2)) * DELTA / 1e12)
                linha["frac_faces_sem_u"] = float(falta.mean())
                linha["SMB"] = smb_ano
                if (ano - 1, ano) in dM and (ano, ano + 1) in dM:
                    dmdt = 0.5 * (dM[(ano - 1, ano)] + dM[(ano, ano + 1)])
                else:
                    dmdt = dM[(ano, ano + 1)]
                linha["dMdt"] = float(dmdt)
                linha["k_medio"] = kmed[ano]
                linha["area_km2"] = P["area_km2"]
                linha["frac_area_preenchida"] = frac_pre
                linha["M_b"] = -(linha["saida_terra"] + linha["saida_mar"] + linha["saida_lateral"])                     + linha["SMB"] - linha["dMdt"]
                res.append(linha)
        return pd.DataFrame(res)

    central = avaliar(gam, c_tab)
    # bootstrap por RGT: γ e alturas refeitos
    bs = []
    for b, p in enumerate(boots_p[:N_BOOT]):
        gb = boots_g[b]
        cb, _ = alturas(df, gb, pesos=p)
        bs.append(avaliar(gb, cb, pesos_tag=f"b{b}"))
        if b % 10 == 0:
            print(f"  bootstrap {b}/{N_BOOT}", flush=True)
    B = pd.concat(bs)
    sd = B.groupby(["caixa", "ano"])[["dMdt", "M_b"]].std().rename(columns=lambda c: "sboot_" + c)
    out = central.set_index(["caixa", "ano"]).join(sd).reset_index()
    out["s_H"] = np.hypot(out.sH_terra, out.sH_mar)
    out["s_u"] = np.sqrt(out.su_terra ** 2 + out.su_mar ** 2 + out.su_lateral ** 2) \
        + sK * (out.saida_terra.abs() + out.saida_mar.abs()) * 0  # K comum às portas: cancela no M_b
    out["s_K"] = sK * (out.saida_terra + out.saida_mar + out.saida_lateral).abs()
    out["s_SMB"] = F_SMB_REL * out.SMB.abs()
    out["s_M_b"] = np.sqrt(out.sboot_M_b ** 2 + out.s_H ** 2 + out.s_u ** 2 + out.s_K ** 2 + out.s_SMB ** 2)
    out.to_csv(OUTT / f"caixa_balanco_anual{SUF}.csv", index=False)
    B.to_csv(INT / f"caixa_bootstrap{SUF}.csv", index=False)
    cols = ["caixa", "ano", "saida_terra", "saida_mar", "saida_lateral", "SMB", "dMdt", "M_b",
            "s_M_b", "sboot_M_b", "s_H", "k_medio", "frac_area_preenchida"]
    print(out[cols].round(2).to_string(), flush=True)
    # período
    per = out.groupby("caixa").apply(lambda d: pd.Series({
        "M_b": d.M_b.mean(), "s_M_b_corr": np.sqrt((d.sboot_M_b.mean()) ** 2 + d.s_H.mean() ** 2
                                                  + d.s_K.mean() ** 2 + (d.s_u ** 2).mean() / len(d)
                                                  + (d.s_SMB ** 2).mean() / len(d)),
        "chi2": float(((d.M_b - d.M_b.mean()) ** 2 / d.s_M_b ** 2).sum()), "n_anos": len(d),
        "area_km2": d.area_km2.iloc[0]}))
    from scipy.stats import chi2 as _chi2
    per["p_var"] = 1 - _chi2.cdf(per.chi2, per.n_anos - 1)
    per.to_csv(OUTT / f"caixa_resumo{SUF}.csv")
    print(per.round(3).to_string())
