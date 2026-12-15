"""Firn (FAC) e ajuste isostático (GIA) amostrados nas células da grade de massa.

Cópia, sem alterar o corpo das funções, das duas funções de `thwaites_dyn.massa.firn_gia` que a
caixa de fluxo (caixa_aterramento.balanco) chama. Não reproduz Meng et al. (2025).

Origem (repositório irmão thwaites-dynamic-thinning, somente leitura):
    src/thwaites_dyn/massa/firn_gia.py
Commit do irmão de onde o código foi copiado: 2cfca43483d6a5d61841684f013c42366062c9cc
Mudança em relação à origem: `ROOT` vem de `derretimento_basal.caminhos.PROJECT`.
Prova: hash AST em `tests/hashes_ast_origem.csv`.
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import xarray as xr

from derretimento_basal import caminhos as paths   # nome curto mantido: as constantes copiadas o usam

ROOT = paths.PROJECT          # no irmão: thwaites_dyn.caminhos.ROOT

AUX = ROOT / "data" / "auxiliares"
GIA_TXT = AUX / "gia_willen2025" / "gia_result.txt"


def fac_nas_celulas(x, y, tc, t0):
    from scipy.interpolate import RegularGridInterpolator
    d = xr.open_dataset(AUX / "gemb_fac_dominio.nc").load()
    tg = d.time.values.astype(float)
    tot = d["total"].values                       # (t, y, x) m de ar
    out = np.full((len(tc), len(x)), np.nan)
    gy, gx = d.y.values, d.x.values
    if gy[0] > gy[-1]:
        gy, tot = gy[::-1], tot[:, ::-1]

    def no_tempo(tt):
        if tt < tg[0] or tt > tg[-1]:
            return None
        i = np.clip(np.searchsorted(tg, tt) - 1, 0, len(tg) - 2)
        f = (tt - tg[i]) / (tg[i + 1] - tg[i])
        return (1 - f) * tot[i] + f * tot[i + 1]
    ref = no_tempo(t0)
    for k, tt in enumerate(tc):
        cam = no_tempo(tt)
        if cam is None:
            continue
        fi = RegularGridInterpolator((gy, gx), cam - ref, bounds_error=False, fill_value=np.nan)
        out[k] = fi(np.c_[y, x])
    return out, float(tg[-1])


def gia_nas_celulas(x, y):
    """h_GIA e σ (mm/a) de Willen 2025, bilinear."""
    from scipy.interpolate import RegularGridInterpolator
    d = pd.read_csv(GIA_TXT, sep=r"\s+", skiprows=1, header=None,
                    names=["x", "y", "lon", "lat", "k", "uk", "h", "uh"])
    xs, ys = np.sort(d.x.unique()), np.sort(d.y.unique())
    out = []
    for c in ("h", "uh"):
        G = d.pivot(index="y", columns="x", values=c).reindex(index=ys, columns=xs).values
        f = RegularGridInterpolator((ys * 1e3, xs * 1e3), G.astype(float), bounds_error=False)
        out.append(f(np.c_[y, x]))
    return out
