# arquivo

Arquivos de resultado que **nenhum leitor** (código, teste, caderno, site, LaTeX, documento) usa, movidos
com `git mv` (conteúdo intacto) na tarefa E4. Nada foi apagado. Para devolver um arquivo, `git mv` de volta.
Os gravadores continuam no código: rodar a etapa recria o arquivo no caminho de origem (hoje em `outputs/`).

Na reorganização de 2026-12-15 esta pasta saiu de `results/arquivo/` para a raiz (`arquivo/`), com
`tables/` → `tabelas/` e `figures/` → `figuras/`; o registro compartilhado de decisões até D46, antes em
`docs/arquivo/`, veio para `arquivo/docs/`. A tabela abaixo dá os caminhos atuais; a coluna da prova
descreve a busca como foi feita em 2026-12-14, com os caminhos da época.

Prova da busca (2026-12-14, no `main` com E2 e E3): `git grep -n -F "<nome-base>"` no repositório inteiro
(`tests/`, `docs/`, notebooks, `Report/`, `Snakefile`) e `grep -rIn -F` em `thwaites-melange-crevasses` e
`thwaites-dynamic-thinning` (sem `.git`, `data`, `logs`, `raw_temp`, `outputs`).

| arquivo (em `arquivo/`) | gravador | por que foi arquivado | prova da busca |
|---|---|---|---|
| `tabelas/L5_faixas_total.csv` | `scripts/derretimento/estimar_derretimento_lingua.py` (função `main`, `--rotulo total`) (rótulo `total`) | sem leitor; diverge das tabelas lidas (n e m_media diferentes de `L5_faixas_lingua_sensibilidade.csv`) | só `Snakefile:41` (declara como saída) e `docs/MAPA_ETAPAS.md`/L90 citam `L5_faixas_total_lingua`, que é outro arquivo; irmãos: 0 |
| `tabelas/L5_faixas_semcorr.csv` | idem (rótulo `semcorr`) | sem leitor | `git grep`: 0 hits; irmãos: 0 |
| `tabelas/L5_faixas_p1.csv` | idem (rótulo `p1`) | sem leitor | `git grep`: 0 hits; irmãos: 0 |
| `tabelas/L5_faixas_p2.csv` | idem (rótulo `p2`) | sem leitor | `git grep`: 0 hits; irmãos: 0 |
| `tabelas/L13/caixa_gamma.csv` | `src/derretimento_basal/caixa_aterramento.py:247` | sem leitor neste repositório | `git grep`: só o gravador; irmãos: só `thwaites-dynamic-thinning/arquivo/` (gerador e doc arquivados) |
| `figuras/melt_alternative_methods_preview.png` | `figuras/lib/style_earthsci.R` (hoje gravado em `outputs/figures/artigo/`, fora do git) | só pré-visualização, sem leitor | `git grep` do nome: 0; irmãos: 0 |
| `figuras/melt_periods_2026_preview.png` | idem | idem | idem |
| `figuras/tongue_melt_periods_preview.png` | idem | idem | idem |
| `figuras/tongue_melt_preview.png` | idem | idem | idem |

O site (`docs/source/`) não referencia nenhum destes arquivos.
