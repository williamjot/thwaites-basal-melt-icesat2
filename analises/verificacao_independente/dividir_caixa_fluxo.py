"""Sub-caixas da caixa de fluxo euleriana no tronco (etapa L13, teste T2).

Reaproveita derretimento_basal.caixa_aterramento.balanco (copiado do irmão) pelos ganchos
CAIXAS_EXTRA e LIMITES do módulo: caixa apoiada (-10 a -3 km de d), caixa junto à linha (-3 a
+5 km) e a referência RM5_tronco, com a porta do mar medida (D27). O sistemático SIS_K da
calibração Sentinel-1 está em config/caixa_fluxo.yaml (lido pelo módulo copiado).

Entradas: <project>/data/interim/caixa/geometria.nc, pontos.parquet
Saídas:   outputs/tables/L13/
Critérios: docs/PRE_REGISTRO.md, L13

As duas variáveis de ambiente abaixo são as da execução registrada (o Snakefile as define).

Uso (da raiz do repositório):
    CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50 python analises/verificacao_independente/dividir_caixa_fluxo.py
"""
import pandas as pd
import xarray as xr

from derretimento_basal import caixa_aterramento
from derretimento_basal import caminhos

C = caixa_aterramento
C.OUTT = caminhos.OUTT / "L13"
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
