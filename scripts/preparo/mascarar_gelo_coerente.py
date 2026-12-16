"""Máscara de gelo coerente na língua da Thwaites, por data.

Um segmento é espesso quando o bordo livre fb = h - geoide + 1,65 m (h já sem maré e DAC) é
>= F; um trecho coerente é uma sequência de segmentos espessos com buracos <= 300 m e
comprimento >= L. Os trechos de cada passagem vão para células de 1 km por ciclo do ICESat-2:
coerente (>= 80 % dos segmentos coerentes), mélange/água (< 20 %), mista; sem dado abaixo de 20
segmentos. A máscara é conferida contra as frentes IceLines mais próximas no tempo. A
classificação e a agregação estão em derretimento_basal.espessura.mascara_coerente; aqui ficam a
conferência com as frentes e as configurações (F, L) testadas (config/preparo.yaml).

Entradas: base ATL06 da plataforma no irmão (meng_twgt/pontos.parquet); fronteiras MEaSUREs;
          frentes IceLines (<workspace>/data/calving_fronts.parquet)
Saídas:   <lingua_data>/interim/mascara_coerente_celulas.parquet; outputs/tables/mascara_coerente_conferencia.csv, mascara_coerente_resumo.csv

Uso (da raiz do repositório):
    python scripts/preparo/mascarar_gelo_coerente.py
"""
from __future__ import annotations

import numpy as np
import pandas as pd

from derretimento_basal import caminhos
from derretimento_basal.config import parametros
from derretimento_basal.espessura.mascara_coerente import celulas, classificar
from derretimento_basal.geometria.dominio import BOX, CEL

PONTOS = caminhos.PROJECT / "data" / "interim" / "meng_twgt" / "pontos.parquet"
MEAS = caminhos.PROJECT / "data" / "auxiliares" / "measures_boundaries_v2"
FRENTES = caminhos.WORKSPACE / "data" / "calving_fronts.parquet"
INT = caminhos.INTERIM
TAB = caminhos.OUTT

PAR = parametros("preparo", "mascarar_gelo_coerente")
CONFIGS = [tuple(c) for c in PAR["CONFIGS"]]     # (F m, L m); a 1ª é a principal


def montante_por_ciclo(G: pd.DataFrame) -> pd.DataFrame:
    """Para cada ciclo: célula a montante (1) / a jusante (0) da frente IceLines mais próxima no tempo."""
    import geopandas as gpd
    import rasterio.features as rf
    import shapely
    from affine import Affine
    from scipy import ndimage as ndi
    nx, ny = int((BOX[1] - BOX[0]) / CEL), int((BOX[3] - BOX[2]) / CEL)
    tr = Affine(CEL, 0, BOX[0], 0, CEL, BOX[2])                       # linha j = y crescente
    ib = gpd.read_file(MEAS / "IceBoundaries_Antarctica_v02.shp").to_crs(3031)
    flut = rf.rasterize([ib[(ib.NAME == "Thwaites") & (ib.TYPE == "FL")].geometry.union_all()],
                        out_shape=(ny, nx), transform=tr).astype(bool)
    gl = gpd.read_file(MEAS / "GroundingLine_Antarctica_v02.shp").to_crs(3031)
    gl = gl[gl.intersects(shapely.box(BOX[0], BOX[2], BOX[1], BOX[3]))]
    gl_px = rf.rasterize([g.boundary if g.geom_type.endswith("Polygon") else g for g in gl.geometry],
                         out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool)
    toque = ndi.binary_dilation(gl_px, iterations=2)
    F = pd.read_parquet(FRENTES)
    F = F[F.shelf.str.startswith("Thwaites")]
    linhas = []
    for c, q in G.groupby("cycle"):
        tc = q.t.mean()
        geoms, datas = [], []
        for sh, f in F.groupby("shelf"):
            k = (f.epoch_year - tc).abs().idxmin()
            geoms.append(shapely.from_wkt(f.loc[k, "wkt"]))
            datas.append(f"{sh}:{f.loc[k, 'epoch_year']:.3f}")
        fr = ndi.binary_dilation(rf.rasterize(geoms, out_shape=(ny, nx), transform=tr, all_touched=True).astype(bool))
        lab, _ = ndi.label(flut & ~fr)
        ids = np.unique(lab[toque & (lab > 0)])
        mont = np.isin(lab, ids[ids > 0])
        jus = flut & ~mont & ~fr
        linhas.append(pd.DataFrame(dict(cycle=c, i=q.i.values, j=q.j.values,
                                        lado=np.where(mont[q.j.values, q.i.values], "montante",
                                                      np.where(jus[q.j.values, q.i.values], "jusante", "fora")),
                                        frentes=";".join(datas))))
    return pd.concat(linhas)


def main() -> int:
    INT.mkdir(parents=True, exist_ok=True)
    TAB.mkdir(parents=True, exist_ok=True)
    P = pd.read_parquet(PONTOS)
    print(f"{len(P)} segmentos", flush=True)
    P = classificar(P, CONFIGS)
    G = celulas(P)
    G = G.merge(montante_por_ciclo(G), on=["cycle", "i", "j"])
    G.to_parquet(INT / "mascara_coerente_celulas.parquet", index=False)
    conf, res = [], []
    for F, L in CONFIGS:
        cl = f"cls_F{F:.0f}_L{L/1e3:.0f}"
        for c, q in G[G.lado != "fora"].groupby("cycle"):
            co = q[q[cl] == "coerente"]
            ju = q[q.lado == "jusante"]
            conf.append(dict(F=F, L=L, cycle=c, t=q.t.mean(), n_coerentes=len(co),
                             frac_coerentes_a_montante=(co.lado == "montante").mean() if len(co) else np.nan,
                             n_jusante=len(ju), frac_jusante_coerente=(ju[cl] == "coerente").mean() if len(ju) else np.nan,
                             area_coerente_montante_km2=int(((q.lado == "montante") & (q[cl] == "coerente")).sum())))
        C = pd.DataFrame([r for r in conf if r["F"] == F and r["L"] == L])
        res.append(dict(F=F, L=L, ciclos=len(C),
                        frac_coerentes_a_montante=C.frac_coerentes_a_montante.median(),
                        frac_jusante_coerente=C.frac_jusante_coerente.median(),
                        ciclos_passam=int(((C.frac_coerentes_a_montante >= 0.8) & (C.frac_jusante_coerente <= 0.2)).sum()),
                        area_coerente_med_km2=C.area_coerente_montante_km2.median()))
    pd.DataFrame(conf).to_csv(TAB / "mascara_coerente_conferencia.csv", index=False)
    R = pd.DataFrame(res)
    R.to_csv(TAB / "mascara_coerente_resumo.csv", index=False)
    pd.set_option("display.width", 200)
    print(R.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
