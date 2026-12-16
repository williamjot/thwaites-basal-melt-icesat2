"""Campo de velocidade ITS_LIVE e divergência do fluxo na grade de 1 km da língua.

- `vel_campos(anos)`: como `nucleo_lagrangiano._vel_campos`, mas com os anos pedidos (o arquivo do
  irmão tem 2019-2025; a função do núcleo usa 2019-2022).
- `usar_velocidade(anos)`: troca `nucleo_lagrangiano._vel_campos` pelo campo dos anos pedidos. A
  troca vale para tudo o que lê o campo depois dela no mesmo processo: `Velocidade` (advecção), o
  sinal de d em `geometria.linha_aterramento` e a divergência. É a forma que o código copiado de
  núcleo aceita sem mudar o corpo das funções. montar_base_espessura e estimar_derretimento_por_periodo a chamam no início.
- `divergencia_grade()`: div v média 2019-2022 na grade da língua.
- `divergencia(anos)`: div v média dos anos pedidos, a partir do campo 2019-2022.
"""
from __future__ import annotations

import numpy as np

from derretimento_basal import nucleo_lagrangiano as nucleo
from derretimento_basal.geometria.dominio import BOX, CEL

ANOS_VEL = list(range(2019, 2026))


def vel_campos(anos=ANOS_VEL):
    """Como nucleo._vel_campos, mas com os anos pedidos (o arquivo do pai tem 2019–2025)."""
    import xarray as xr
    from scipy import ndimage as ndi
    v = xr.open_dataset(nucleo.VEL)
    v = v.sel(x=slice(nucleo.BOX[0] - 20e3, nucleo.BOX[1] + 20e3), y=slice(nucleo.BOX[2] - 20e3, nucleo.BOX[3] + 20e3))
    v = v.sel(time=v.time.dt.year.isin(anos))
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
    anos_c = v.time.dt.year.values + 0.5
    if Y[0] > Y[-1]:
        Y = Y[::-1]
        out = [a[:, ::-1, :] for a in out]
    return X, Y, out[0], out[1], anos_c


def usar_velocidade(anos=ANOS_VEL):
    """Troca o campo de velocidade do núcleo lagrangiano (advecção, sinal de d, divergência) pelo dos anos pedidos."""
    cache = {}

    def f():
        if "c" not in cache:
            cache["c"] = vel_campos(anos)
        return cache["c"]
    nucleo._vel_campos = f


def divergencia_grade():
    from scipy.interpolate import RegularGridInterpolator
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    X, Y, VX, VY, _ = nucleo._vel_campos()
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GY.ravel(), GX.ravel()]
    vx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)(pts).reshape(GX.shape)
    vy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)(pts).reshape(GX.shape)
    return nucleo.div_plano(vx, vy, CEL)


def divergencia(anos) -> np.ndarray:
    from scipy.interpolate import RegularGridInterpolator
    gx = np.arange(BOX[0] + CEL / 2, BOX[1], CEL)
    gy = np.arange(BOX[2] + CEL / 2, BOX[3], CEL)
    X, Y, VX, VY, A = nucleo._vel_campos()
    k = np.isin(np.floor(A).astype(int), anos)
    GX, GY = np.meshgrid(gx, gy)
    pts = np.c_[GY.ravel(), GX.ravel()]
    vx = RegularGridInterpolator((Y, X), VX[k].mean(0), bounds_error=False)(pts).reshape(GX.shape)
    vy = RegularGridInterpolator((Y, X), VY[k].mean(0), bounds_error=False)(pts).reshape(GX.shape)
    return nucleo.div_plano(vx, vy, CEL)
