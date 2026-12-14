"""L13 (T2) - Sub-boxes of the Eulerian flux box on the trunk.

Reuses derretimento_basal.caixa_aterramento.balanco (copied from the companion project) with its CAIXAS_EXTRA / LIMITES
hooks: grounded box (-10 to -3 km of d), box at the line (-3 to +5 km) and the reference
RM5_tronco, measured sea gate (D27).
Environment: CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50

Outputs: results/tables/L13/
Criteria: docs/preregistration.md, L13

Run (from the repository root):
    python workflow/caixa_fluxo/dividir_caixa_fluxo.py
"""
from pathlib import Path

import pandas as pd
import xarray as xr
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))
from derretimento_basal import paths  # noqa: E402
from derretimento_basal import caixa_aterramento  # noqa: E402

C = caixa_aterramento
C.OUTT = paths.TABLES / "L13"
C.SUF = "_L13"


def caixas(g, gelo, sl):
    du = g.d_uni.values
    return {"apoiada_tronco": gelo & sl & (du >= -10e3) & (du <= -3e3),
            "junto_RM5_tronco": gelo & sl & (du > -3e3) & (du <= 5e3),
            "RM5_tronco": gelo & sl & (du >= -10e3) & (du <= 5e3)}


C.CAIXAS_EXTRA = caixas
C.LIMITES = {"apoiada_tronco": (-10e3, -3e3), "junto_RM5_tronco": (-3e3, 5e3)}


def main():
    g = xr.open_dataset(C.INT / "geometria.nc").load()
    df = pd.read_parquet(C.INT / "pontos.parquet")
    C.balanco(g, df)


if __name__ == "__main__":
    main()
