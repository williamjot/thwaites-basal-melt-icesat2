"""Distância assinada à linha de aterramento InSAR (km, positiva a jusante).

Duas versões, com o mesmo esquema (transformada de distância numa grade de 100 m e sinal dado pela
velocidade média: positivo quando o vetor linha -> ponto aponta no sentido do fluxo):

- `distancia_por_ano`: linha InSAR do mesmo ano do segmento (L04/L05; antes em L05);
- `distancia_composta`: linha composta do ano, completada com pixels dos anos vizinhos a mais de
  BUF_GL da linha já montada (erro A10; L10 e L11; antes em L10).

A velocidade vem de `metodo_meng2025._vel_campos`, lida no momento da chamada: depois de
`forcantes.velocidade.usar_velocidade()` ela é a de 2019-2025 (como em L10 e L11).
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal import metodo_meng2025 as meng
from derretimento_basal.geometria.dominio import BOX

GL_INSAR = caminhos.WORKSPACE / "data" / "grounding" / "processed" / "InSAR_GL_ASE_v02.1.gpkg"
GRID_D = 100.0                                    # m, grade da distância à linha
ANOS_GL = list(range(2016, 2026))                 # linhas InSAR usadas na composição
BUF_GL = 5000.0                                   # m, distância mínima de um pixel vizinho à linha já montada


def distancia_por_ano(P: pd.DataFrame) -> np.ndarray:
    """d (km, + a jusante) à linha InSAR do mesmo ano, por transformada de distância em 100 m."""
    import geopandas as gpd
    import rasterio.features as rf
    import shapely
    from affine import Affine
    from scipy import ndimage as ndi
    from scipy.interpolate import RegularGridInterpolator
    gl = gpd.read_file(GL_INSAR).to_crs(3031)
    gl["ano"] = pd.to_datetime(gl.Date_1).dt.year
    mg = 20e3
    B = (BOX[0] - mg, BOX[1] + mg, BOX[2] - mg, BOX[3] + mg)
    gl = gl[gl.intersects(shapely.box(B[0], B[2], B[1], B[3]))]
    nx, ny = int((B[1] - B[0]) / GRID_D), int((B[3] - B[2]) / GRID_D)
    tr = Affine(GRID_D, 0, B[0], 0, GRID_D, B[2])
    X, Y, VX, VY, _ = meng._vel_campos()
    ivx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)
    ivy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)
    out = np.full(len(P), np.nan)
    ano = np.floor(P.t.values).astype(int)
    for a in np.unique(ano):
        u = shapely.line_merge(gl[gl.ano == a].geometry.union_all())
        partes = [g for g in getattr(u, "geoms", [u]) if not (g.is_closed and g.length < 50e3)]
        px = rf.rasterize(partes, out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool)
        dist, (ji, ii) = ndi.distance_transform_edt(~px, return_indices=True)
        m = ano == a
        i = np.clip(((P.x.values[m] - B[0]) // GRID_D).astype(int), 0, nx - 1)
        j = np.clip(((P.y.values[m] - B[2]) // GRID_D).astype(int), 0, ny - 1)
        gx = B[0] + (ii[j, i] + 0.5) * GRID_D
        gy = B[2] + (ji[j, i] + 0.5) * GRID_D
        yx = np.c_[P.y.values[m], P.x.values[m]]
        s = np.sign((P.x.values[m] - gx) * ivx(yx) + (P.y.values[m] - gy) * ivy(yx))
        out[m] = s * dist[j, i] * GRID_D / 1e3
        print(f"  {a}: {m.sum()} segmentos; linha InSAR {a} ({len(partes)} partes)", flush=True)
    return out


def _grade_gl():
    from affine import Affine
    mg, GD = 20e3, GRID_D
    B = (BOX[0] - mg, BOX[1] + mg, BOX[2] - mg, BOX[3] + mg)
    nx, ny = int((B[1] - B[0]) / GD), int((B[3] - B[2]) / GD)
    return B, nx, ny, Affine(GD, 0, B[0], 0, GD, B[2]), GD


def linhas_compostas():
    """Raster (100 m) da linha por ano: pixels do ano a + pixels dos anos vizinhos (ordem de |b − a|)
    a mais de 5 km da linha já montada (erro A10). Composição em raster: a vetorial estoura a memória."""
    import geopandas as gpd
    import rasterio.features as rf
    import shapely
    from scipy import ndimage as ndi
    fc = caminhos.INTERIM / "L10_linhas_compostas.npz"
    if fc.is_file():
        z = np.load(fc)
        return {int(k): z[k] for k in z.files}
    B, nx, ny, tr, GD = _grade_gl()
    gl = gpd.read_file(GL_INSAR).to_crs(3031)
    gl["ano"] = pd.to_datetime(gl.Date_1).dt.year
    gl = gl[gl.intersects(shapely.box(B[0], B[2], B[1], B[3]))]
    por_ano = {}
    for a in ANOS_GL:
        g = gl[gl.ano == a]
        if not len(g):
            continue
        u = shapely.line_merge(g.geometry.union_all())
        partes = [p for p in getattr(u, "geoms", [u]) if p.length > 0 and not (p.is_closed and p.length < 50e3)]
        if partes:
            por_ano[a] = rf.rasterize(partes, out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool)
    out = {}
    for a in range(2019, 2026):
        comp = por_ano.get(a, np.zeros((ny, nx), bool)).copy()
        for b in sorted((b for b in por_ano if b != a), key=lambda b: (abs(b - a), b)):
            longe = ndi.distance_transform_edt(~comp) * GD > BUF_GL if comp.any() else np.ones_like(comp)
            comp |= por_ano[b] & longe
        out[a] = comp
    np.savez_compressed(fc, **{str(a): m for a, m in out.items()})
    return out


_LC = {}


def distancia_composta(P: pd.DataFrame) -> np.ndarray:
    """Como distancia_por_ano, mas com a linha composta do ano (t fora de 2019–2025 vai ao ano mais próximo)."""
    from scipy import ndimage as ndi
    from scipy.interpolate import RegularGridInterpolator
    if "lc" not in _LC:
        _LC["lc"] = linhas_compostas()
    lc = _LC["lc"]
    B, nx, ny, tr, GD = _grade_gl()
    X, Y, VX, VY, _ = meng._vel_campos()
    ivx = RegularGridInterpolator((Y, X), VX.mean(0), bounds_error=False)
    ivy = RegularGridInterpolator((Y, X), VY.mean(0), bounds_error=False)
    out = np.full(len(P), np.nan)
    ano = np.clip(np.floor(P.t.values).astype(int), 2019, 2025)
    for a in np.unique(ano):
        dist, (ji, ii) = ndi.distance_transform_edt(~lc[a], return_indices=True)
        m = ano == a
        i = np.clip(((P.x.values[m] - B[0]) // GD).astype(int), 0, nx - 1)
        j = np.clip(((P.y.values[m] - B[2]) // GD).astype(int), 0, ny - 1)
        gx = B[0] + (ii[j, i] + 0.5) * GD
        gy = B[2] + (ji[j, i] + 0.5) * GD
        yx = np.c_[P.y.values[m], P.x.values[m]]
        s = np.sign((P.x.values[m] - gx) * ivx(yx) + (P.y.values[m] - gy) * ivy(yx))
        out[m] = s * dist[j, i] * GD / 1e3
        del dist, ji, ii
    return out
