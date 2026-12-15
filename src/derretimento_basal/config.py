"""Leitura dos parâmetros das etapas em config/*.yaml.

Cada arquivo de config/ reúne os parâmetros de uma pasta de scripts (preparo.yaml para
scripts/preparo/, derretimento.yaml para scripts/derretimento/, e assim por diante). Dentro dele há
uma seção por script, com o nome do arquivo sem .py, e uma seção "compartilhados" com os
parâmetros que mais de um script da pasta usa (assim cada valor existe num só lugar):

    # config/derretimento.yaml
    compartilhados:
      G_JK: 5                   # estimar_derretimento_origem_periodo, cruzar_linha_aterramento, ...
    cruzar_linha_aterramento:   # scripts/derretimento/cruzar_linha_aterramento.py
      FX: [[0, 1], [1, 2], ...]

No script:

    from derretimento_basal.config import parametros
    PAR = parametros("derretimento", "cruzar_linha_aterramento")   # compartilhados + seção
    G_JK = PAR["G_JK"]

Os nomes das chaves são os mesmos das constantes no código, para que um grep encontre os dois.
O YAML não tem tuplas: onde o código usava tupla, o script converte com tuple(...). Números com
expoente precisam de ponto decimal no YAML (1.0e3, não 1e3), senão o PyYAML os lê como texto.
"""
from __future__ import annotations

from functools import lru_cache
from typing import Any

import yaml

from derretimento_basal.caminhos import CONFIG


@lru_cache(maxsize=None)
def _arquivo(nome: str) -> dict:
    with open(CONFIG / f"{nome}.yaml", encoding="utf-8") as f:
        return yaml.safe_load(f) or {}


def parametros(arquivo: str, etapa: str) -> dict[str, Any]:
    """Parâmetros de config/<arquivo>.yaml: a seção "compartilhados" mais a seção `etapa`
    (nome do script sem .py)."""
    dados = _arquivo(arquivo)
    if etapa not in dados:
        raise KeyError(f"config/{arquivo}.yaml não tem a seção {etapa!r}")
    comum = dict(dados.get("compartilhados") or {})
    proprio = dict(dados[etapa] or {})
    repetidos = set(comum) & set(proprio)
    if repetidos:
        raise KeyError(f"config/{arquivo}.yaml: {sorted(repetidos)} em 'compartilhados' e em {etapa!r}")
    return {**comum, **proprio}
