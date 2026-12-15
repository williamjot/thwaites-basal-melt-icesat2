"""Funções do método de entrada e saída (IOM) usadas pela caixa de fluxo: calibração da velocidade e
interpolação bilinear.

Cópia, sem alterar o corpo das funções, de `k_s1` e `_bil` de `thwaites_dyn.massa.entrada_saida`.
Não reproduz Meng et al. (2025).

Origem (repositório irmão thwaites-dynamic-thinning, somente leitura):
    src/thwaites_dyn/massa/entrada_saida.py
Commit do irmão de onde o código foi copiado: 2cfca43483d6a5d61841684f013c42366062c9cc
Mudanças em relação à origem (só estas):
  - `ROOT` vem de `derretimento_basal.caminhos.PROJECT`;
  - `SIS_K` vem de `config/caixa_fluxo.yaml` (seção `dividir_caixa_fluxo`), com o valor 0,02 de
    `calcular_entrada_saida.SIS_K` em config/balanco_massa.yaml do irmão, no commit acima (a origem
    o lê por `thwaites_dyn.config.parametros`). O valor depende da decisão A6, aberta no irmão.
Prova: hash AST em `tests/hashes_ast_origem.csv`.

`k_s1` lê `<project_dir>/outputs/tables/velocidade_s1_resumo.csv` (arquivo do irmão, fora daqui).
"""
from __future__ import annotations

import numpy as np
import pandas as pd
import yaml

from derretimento_basal import caminhos as paths   # nome curto mantido: as constantes copiadas o usam

ROOT = paths.PROJECT          # no irmão: thwaites_dyn.caminhos.ROOT
# sistemático declarado da calibração S1 (fração); config/caixa_fluxo.yaml (depende da decisão A6 do irmão)
SIS_K = yaml.safe_load((paths.REPO / "config" / "caixa_fluxo.yaml").read_text(encoding="utf-8"))["dividir_caixa_fluxo"]["SIS_K"]

OUTT = ROOT / "outputs" / "tables"


def k_s1():
    """Escala S1/ITS_LIVE da etapa calibrar_velocidade_sentinel1 (média entre pares) e seu σ."""
    r = pd.read_csv(OUTT / "velocidade_s1_resumo.csv").set_index("produto").loc["ITS"]
    return float(r.k_medio), float(np.hypot(r.ep_entre_pares, SIS_K))


def _bil(gx, gy, campo, x, y):
    from scipy.interpolate import RegularGridInterpolator
    if gy[0] > gy[-1]:
        gy, campo = gy[::-1], campo[::-1]
    return RegularGridInterpolator((gy, gx), campo, bounds_error=False,
                                   fill_value=np.nan)(np.c_[y, x])
