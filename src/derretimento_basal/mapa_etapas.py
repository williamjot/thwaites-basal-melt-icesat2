"""Mapa explícito das etapas: identificador (L-id) -> caminho do script, relativo à raiz do repositório.

É a única fonte da correspondência identificador -> arquivo. `steps.load_step` e
`tests/test_layout.py` leem este dicionário; `docs/MAPA_ETAPAS.md` e o `Snakefile` o repetem para
leitura humana (o teste de layout confere que os três concordam).

Os identificadores L02…L13 vêm do pré-registro (docs/preregistration.md) e não mudam. L90 é a
exportação de tabelas derivadas (tarefa E3): não faz parte do pré-registro e só recebeu um L-id
porque o carregador e os testes exigem esse formato.
"""
from __future__ import annotations

ETAPAS: dict[str, str] = {
    "L02": "workflow/preparo/mascarar_gelo_coerente.py",
    "L06a": "workflow/preparo/montar_base_atl06.py",
    "L10": "workflow/preparo/montar_base_espessura.py",
    "L03": "workflow/erro_hidrostatico/avaliar_erro_hidrostatico.py",
    "L03b": "workflow/erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py",
    "L05": "workflow/derretimento/estimar_derretimento_lingua.py",
    "L05c": "workflow/derretimento/estimar_derretimento_origem_periodo.py",
    "L08": "workflow/derretimento/comparar_metodos_derretimento.py",
    "L09": "workflow/derretimento/cruzar_linha_aterramento.py",
    "L11": "workflow/derretimento/estimar_derretimento_por_periodo.py",
    "L13": "workflow/caixa_fluxo/dividir_caixa_fluxo.py",
    "L90": "workflow/exportacao/exportar_tabelas_derivadas.py",
}
