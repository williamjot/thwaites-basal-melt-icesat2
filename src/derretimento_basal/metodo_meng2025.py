"""Reprodução direta do método de Meng, X. et al. (2025), Variability in ice shelf basal melting in the
Amundsen Sea Embayment from 2019 to 2023, Environ. Res. Lett. 20, 084016,
doi:10.1088/1748-9326/ade729.

Este módulo traz, sem alterar o corpo das funções, o trecho da reprodução do método de Meng que
as etapas L03, L03b, L05, L05c, L08, L09, L10 e L11 deste repositório usam: leitura do campo de
velocidade anual, interpolação da velocidade no tempo, SMB e firn, ajuste de plano por célula
(termo a6 = dh/dt) e divergência do fluxo. Não traz os estágios de máscara, pontos, euleriano,
lagrangiano e série final (`estagio_*`), que nenhuma etapa chama.

Origem (repositório irmão thwaites-dynamic-thinning, somente leitura):
    arquivo/experimentos/derretimento_basal/comum/meng2025.py
    arquivo/experimentos/derretimento_basal/replicar_meng2025.py   (cabeçalho: o que a réplica faz)
Commit do irmão de onde o código foi copiado: 2cfca43483d6a5d61841684f013c42366062c9cc

O que foi mudado em relação à origem (e só isto):
  - `ROOT` e `PAI` vêm de `derretimento_basal.caminhos` (PROJECT e WORKSPACE), no lugar de
    `thwaites_dyn.caminhos`; os valores são os mesmos da origem com a configuração atual;
  - `RHO_I` e `RHO_W` são literais (917,0 e 1028,0), os valores de `thwaites_dyn.constantes`
    no commit acima;
  - os comentários "MENG ET AL. (2025)" antes de cada função, sem efeito no código.
O corpo de cada função e de cada constante é idêntico ao da origem; a prova é o hash AST em
`tests/hashes_ast_origem.csv`, conferido por `tests/test_copias_irmao.py`.

Desvios do irmão em relação ao artigo (por exemplo MDT -1,65 m e preenchimento do GEMB por IDW)
estão em docs/REPLICA_MENG2025.md do irmão; este repositório não os assume como método próprio
(AGENTS.md, seção 2: nenhum trabalho anterior é âncora).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos as paths   # nome curto mantido: as constantes copiadas o usam

ROOT = paths.PROJECT          # no irmão: thwaites_dyn.caminhos.ROOT (raiz do repositório irmão)
PAI = paths.WORKSPACE         # no irmão: thwaites_dyn.caminhos.PAI (= ROOT.parents[1] = workspace_dir)
RHO_I = 917.0                 # thwaites_dyn.constantes.RHO_I
RHO_W = 1028.0                # thwaites_dyn.constantes.RHO_W

OUT = ROOT / "data" / "interim" / "meng"
MEAS = ROOT / "data" / "auxiliares" / "measures_boundaries_v2"
VEL = PAI / "data" / "velocity_itslive_annual.nc"
RACMO = PAI / "data" / "basal_forcing" / "racmo_smb_ase_2018_2022.nc"
IMAU = PAI / "data" / "basal_forcing" / "imau_fdm_fac_ase_2018_2023.nc"
GEMB = ROOT / "data" / "auxiliares" / "gemb_smb_dominio.nc"
K = RHO_W / (RHO_W - RHO_I)                      # 9,261
T0 = 2021.5                                      # jul/2021
BOX = (-1640e3, -1460e3, -530e3, -380e3)         # xmin, xmax, ymin, ymax (TEIS + margem)
PLAT = "teis"                                    # "teis" (Meng) ou "twgt" (língua; não feita por Meng)


# Infraestrutura da reprodução de Meng et al. (2025): escolhe a plataforma (TEIS ou TWGT) e a
# pasta de cache lida pelas demais funções. Não é um passo do método.
def configurar(plat: str) -> None:
    """Plataforma-alvo: muda a pasta de cache e o nome das tabelas. TEIS mantém os caminhos originais."""
    global PLAT, OUT
    assert plat in ("teis", "twgt")
    PLAT = plat
    OUT = ROOT / "data" / "interim" / ("meng" if plat == "teis" else f"meng_{plat}")


# MENG ET AL. (2025), passo reproduzido do método: forçante de velocidade.
# Campos vx, vy anuais 2019-2022 em 480 m (mediana de 4x4 pixels de 120 m), que alimentam a
# advecção das pegadas e o fluxo H v (passos lagrangiano e de divergência).
def _vel_campos():
    """vx, vy anuais 2019–2022 em 480 m (mediana de 4×4 pixels de 120 m), NaN preenchido por vizinho."""
    import xarray as xr
    from scipy import ndimage as ndi
    v = xr.open_dataset(VEL)
    v = v.sel(x=slice(BOX[0] - 20e3, BOX[1] + 20e3), y=slice(BOX[2] - 20e3, BOX[3] + 20e3))
    v = v.sel(time=v.time.dt.year.isin([2019, 2020, 2021, 2022]))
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
    anos = v.time.dt.year.values + 0.5
    assert np.all(np.diff(Y) > 0)
    return X, Y, out[0], out[1], anos      # y crescente


# MENG ET AL. (2025), passo reproduzido do método: advecção.
# Interpola o campo de velocidade no espaço (por ano) e no tempo (cúbica entre os centros dos
# anos), para levar cada pegada até a época de referência (passo lagrangiano).
class Velocidade:
    """v(x, y, t): bicúbica (ou linear) no espaço por ano; cúbica no tempo entre centros, constante fora."""

    def __init__(self, metodo="cubic"):
        from scipy.interpolate import CubicSpline, RegularGridInterpolator
        X, Y, VX, VY, anos = _vel_campos()
        self.anos = anos
        self.ix = [RegularGridInterpolator((Y, X), VX[k], method=metodo, bounds_error=False, fill_value=np.nan) for k in range(len(anos))]
        self.iy = [RegularGridInterpolator((Y, X), VY[k], method=metodo, bounds_error=False, fill_value=np.nan) for k in range(len(anos))]
        eye = np.eye(len(anos))
        self.base = [CubicSpline(anos, eye[k]) for k in range(len(anos))]

    def pesos(self, t):
        tc = np.clip(np.atleast_1d(t), self.anos[0], self.anos[-1])
        return np.stack([b(tc) for b in self.base], axis=-1)

    def __call__(self, x, y, t):
        pts = np.c_[y, x]
        w = self.pesos(t)
        if w.shape[0] == 1:
            w = np.repeat(w, len(x), axis=0)
        vx = sum(w[:, k] * self.ix[k](pts) for k in range(len(self.anos)))
        vy = sum(w[:, k] * self.iy[k](pts) for k in range(len(self.anos)))
        return vx, vy


# Auxiliar de smb_e_firn (MENG ET AL. 2025, forçantes): interpolação por inverso do quadrado da distância.
def _idw(xs, ys, xq, yq, k=4):
    from scipy.spatial import cKDTree
    d, i = cKDTree(np.c_[xs, ys]).query(np.c_[xq, yq], k=k)
    w = 1.0 / np.maximum(d, 1.0) ** 2
    return i, w / w.sum(axis=1, keepdims=True)


# MENG ET AL. (2025), passo reproduzido do método: forçantes de superfície.
# SMB RACMO (2019-2022) com GEMB em 2023 corrigido por viés, e FAC (firn) IMAU, interpolados
# por IDW para os pontos pedidos.
def smb_e_firn(xq, yq):
    """Séries no tempo (decimal) para os pontos xq, yq: SMB em kg m⁻² a⁻¹ (RACMO; 2023 GEMB + viés) e FAC (m)."""
    import xarray as xr
    r = xr.open_dataset(RACMO)
    i, w = _idw(r.x.values, r.y.values, xq, yq)
    smb_r = (r.smb_monthly.values[:, i] * w[None]).sum(-1) * 12.0          # kg m⁻² a⁻¹ (mensal acumulado × 12)
    t_r = r.time.values
    g = xr.open_dataset(GEMB)
    # GEMB é produto de gelo apoiado: parte da plataforma não tem valor. Preenche pelo IDW dos
    # 4 nós válidos mais próximos (desvio declarado em docs/REPLICA_MENG2025.md).
    gxx, gyy = np.meshgrid(g.x.values, g.y.values)
    A = g.accum_SMB.values.reshape(len(g.time), -1)
    okg = np.isfinite(A).all(0)
    ig, wg = _idw(gxx.ravel()[okg], gyy.ravel()[okg], xq, yq)
    acc = (A[:, okg][:, ig] * wg[None]).sum(-1)                                 # m gelo acumulado
    t_g = g.time.values
    tm = 0.5 * (t_g[1:] + t_g[:-1])
    smb_g = np.diff(acc, axis=0) / np.diff(t_g)[:, None] * RHO_I              # kg m⁻² a⁻¹
    # viés RACMO − GEMB 2019–2022 por ponto
    mr = (t_r >= 2019.0) & (t_r < 2023.0)
    mg = (tm >= 2019.0) & (tm < 2023.0)
    vies = smb_r[mr].mean(0) - smb_g[mg].mean(0)
    m23 = (tm >= 2023.0) & (tm < 2024.0)
    t_s = np.r_[t_r[mr], tm[m23]]
    smb = np.r_[smb_r[mr], smb_g[m23] + vies[None]]
    f = xr.open_dataset(IMAU)
    # 28 % dos nós IMAU de 27 km são oceano na máscara do modelo; NaN contaminava o IDW e deixava
    # 3/4 da plataforma sem H. IDW só com nós válidos (extrapola até ~1 célula de 27 km).
    F = f.fac.values
    okf = np.isfinite(F).all(0)
    i2, w2 = _idw(f.x.values[okf], f.y.values[okf], xq, yq)
    fac = (F[:, okf][:, i2] * w2[None]).sum(-1)
    return t_s, smb, f.time.values, fac, vies


# MENG ET AL. (2025), passo reproduzido do método: ajuste de plano por célula.
# h = h0 + a1 x + a2 y + a3 x^2 + a4 y^2 + a5 xy + a6 (t - T0), com corte iterativo (15 m, 3 sigma).
# a6 é a taxa de variação da altura (dh/dt) da célula.
def ajuste_plano(dx, dy, t, h, n_min=30):
    """h = h0 + a1x + a2y + a3x² + a4y² + a5xy + a6(t−T0) + r; MQ com corte iterativo (15 m, 3σ)."""
    ok = np.ones(len(h), bool)
    X = np.c_[np.ones_like(dx), dx, dy, dx * dx, dy * dy, dx * dy, t - T0]
    for _ in range(10):
        if ok.sum() < n_min or np.ptp(t[ok]) < 2.0:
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
    return dict(h0=b[0], a6=b[6], se_a6=float(np.sqrt(cov[6, 6])), ok=ok, r=r)


# MENG ET AL. (2025), passo reproduzido do método: divergência do fluxo.
# d(qx)/dx + d(qy)/dy por plano local em 3x3 células (Savitzky-Golay de 1ª ordem).
def div_plano(qx, qy, passo):
    """∂qx/∂x + ∂qy/∂y por plano local em 3×3 células (Savitzky–Golay de 1ª ordem)."""
    ny, nx = qx.shape
    out = np.full_like(qx, np.nan)
    off = np.array([(a, b) for a in (-1, 0, 1) for b in (-1, 0, 1)])
    for j in range(1, ny - 1):
        for i in range(1, nx - 1):
            ax = qx[j + off[:, 0], i + off[:, 1]]
            ay = qy[j + off[:, 0], i + off[:, 1]]
            ok = np.isfinite(ax) & np.isfinite(ay)
            if ok.sum() < 6:
                continue
            X = np.c_[np.ones(ok.sum()), off[ok, 1] * passo, off[ok, 0] * passo]
            bx = np.linalg.lstsq(X, ax[ok], rcond=None)[0]
            by = np.linalg.lstsq(X, ay[ok], rcond=None)[0]
            out[j, i] = bx[1] + by[2]
    return out
