"""Marca todas as etapas do Snakefile como feitas, sem rodar nada.

Para uma máquina que já tem os resultados (<lingua_data>/interim e outputs/) de antes do
Snakefile: cria as marcas logs/etapas/<etapa>.ok que faltam e põe a data delas na ordem do grafo,
para que o Snakemake só rode de novo o que mudar daqui em diante.

Uso (da raiz do repositório):
    python scripts/marcar_etapas_feitas.py
    snakemake -n tudo        # deve dizer "Nothing to be done"
"""
from __future__ import annotations

import re
import subprocess
import sys

from derretimento_basal.caminhos import ROOT


def etapas() -> list[str]:
    texto = (ROOT / "Snakefile").read_text(encoding="utf-8")
    bloco = texto[texto.index("ETAPAS = {"):texto.index("\nAMBIENTE = {")]
    nomes = re.findall(r'^\s+"(\w+)": \(', bloco, flags=re.M)
    return nomes + ["desenhar_figuras_relatorio"]


def main() -> int:
    d = ROOT / "logs" / "etapas"
    d.mkdir(parents=True, exist_ok=True)
    novas = 0
    for e in etapas():
        f = d / f"{e}.ok"
        if not f.exists():
            f.touch()
            novas += 1
    print(f"{novas} marcas criadas em {d.relative_to(ROOT)}")
    # acerta as datas na ordem do grafo (as figuras do artigo já existem em outputs/)
    return subprocess.call(["snakemake", "-c1", "--touch", "tudo"], cwd=ROOT)


if __name__ == "__main__":
    sys.exit(main())
