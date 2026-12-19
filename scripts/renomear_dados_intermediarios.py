"""Renomeia os arquivos intermediários de <lingua_data>/interim para os nomes que o código usa.

Os arquivos intermediários (máscara coerente, segmentos, base ATL06, base de espessura, caches das
células) tinham um prefixo de etapa no nome. O código passou a usar o assunto da etapa como prefixo
(`base_atl06.parquet`, `segmentos_espessura.parquet`, `travessia_linha_celulas_*.csv`…). Este script
faz a mesma troca nos arquivos de uma máquina com dados de nome antigo. Só renomeia: não lê nem
regrava conteúdo, e não sobrescreve um arquivo que já exista com o nome novo.

Sem `--aplicar`, só mostra o que faria. Os repositórios irmãos (`thwaites-crevasses` e
`thwaites-melange`) leem alguns desses arquivos e usam os nomes novos.

Uso (da raiz do repositório):
    python scripts/renomear_dados_intermediarios.py            # mostra as trocas
    python scripts/renomear_dados_intermediarios.py --aplicar  # renomeia
"""
from __future__ import annotations

import re
import sys

from derretimento_basal.caminhos import INTERIM

EXATOS = {"L4_segmentos.parquet": "segmentos_espessura.parquet"}
PREFIXO = {
    "2": "mascara_coerente_", "3": "erro_hidrostatico_", "3b": "erro_hidrostatico_coerente_",
    "5": "derretimento_", "5c": "origem_periodo_", "6a": "base_", "8": "metodos_alternativos_",
    "9": "travessia_linha_", "10": "base_espessura_", "11": "derretimento_periodo_",
}
ANTIGO = re.compile(r"^L(3b|5c|6a|10|11|2|3|5|8|9)_")


def novo_nome(nome: str) -> str | None:
    if nome in EXATOS:
        return EXATOS[nome]
    m = ANTIGO.match(nome)
    return PREFIXO[m.group(1)] + nome[m.end():] if m else None


def main(aplicar: bool) -> None:
    trocas = [(p, p.with_name(n)) for p in sorted(INTERIM.iterdir()) if (n := novo_nome(p.name))]
    if not trocas:
        print(f"nada a renomear em {INTERIM}")
        return
    for velho, novo in trocas:
        if novo.exists():
            print(f"PULA (já existe {novo.name}): {velho.name}")
            continue
        print(f"{velho.name} -> {novo.name}")
        if aplicar:
            velho.rename(novo)
    if not aplicar:
        print("\nnada foi renomeado; rode com --aplicar")


if __name__ == "__main__":
    main("--aplicar" in sys.argv)
