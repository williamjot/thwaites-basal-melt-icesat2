"""Cada caderno de notebooks/ roda do começo ao fim contra as tabelas versionadas.

O site mostra as saídas gravadas nos .ipynb e não executa nada (nb_execution_mode = "off"). Este
teste fecha a lacuna: se uma tabela de outputs/ mudar de colunas, ou se o código de um caderno
quebrar, o caderno deixa de rodar e o teste falha, em vez de o site continuar mostrando uma saída
antiga. O teste não regrava os cadernos (a execução é em memória) e não compara as saídas novas
com as gravadas: figuras e números com ruído aleatório mudariam a cada versão das bibliotecas.

Os cadernos só leem outputs/ e resources/ do próprio repositório; não precisam de config/paths.yaml
nem das pastas de dados. Precisam de numpy, pandas, matplotlib, scipy, nbformat, nbclient e um
kernel python3 (ipykernel). Sem nbclient ou sem kernel, o teste é pulado, não falha.

Uso (da raiz do repositório):
    PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider tests/test_cadernos.py
"""
from __future__ import annotations

from pathlib import Path

import pytest

RAIZ = Path(__file__).resolve().parents[1]
CADERNOS = sorted((RAIZ / "notebooks").rglob("*.ipynb"))
CADERNOS = [p for p in CADERNOS if ".ipynb_checkpoints" not in p.parts]


def test_ha_cadernos():
    assert len(CADERNOS) >= 12, f"esperava pelo menos os cadernos 00–11, achei {len(CADERNOS)}"


@pytest.mark.parametrize("caderno", CADERNOS, ids=[p.relative_to(RAIZ / "notebooks").as_posix() for p in CADERNOS])
def test_caderno_roda(caderno: Path):
    nbformat = pytest.importorskip("nbformat")
    nbclient = pytest.importorskip("nbclient")
    pytest.importorskip("ipykernel")
    from nbclient.exceptions import CellExecutionError

    nb = nbformat.read(caderno, as_version=4)
    cliente = nbclient.NotebookClient(nb, timeout=600, kernel_name="python3",
                                      resources={"metadata": {"path": str(caderno.parent)}})
    try:
        cliente.execute()
    except CellExecutionError as erro:
        pytest.fail(f"{caderno.name} parou numa célula:\n{str(erro)[-2000:]}")
