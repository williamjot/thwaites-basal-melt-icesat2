# results/arquivo

Arquivos de resultado que **nenhum leitor** (código, teste, caderno, site, LaTeX, documento) usa, movidos
com `git mv` (conteúdo intacto) na tarefa E4. Nada foi apagado. Para devolver um arquivo, `git mv` de volta.
Os gravadores continuam no código: rodar a etapa recria o arquivo no caminho antigo.

Prova da busca (2026-12-14, no `main` com E2 e E3): `git grep -n -F "<nome-base>"` no repositório inteiro
(`tests/`, `docs/`, notebooks, `Report/`, `Snakefile`) e `grep -rIn -F` em `thwaites-melange-crevasses` e
`thwaites-dynamic-thinning` (sem `.git`, `data`, `logs`, `raw_temp`, `outputs`).

| arquivo (em `arquivo/`) | gravador | por que foi arquivado | prova da busca |
|---|---|---|---|
| `tables/L5_faixas_total.csv` | `workflow/derretimento/estimar_derretimento_lingua.py:214` (rótulo `total`) | sem leitor; diverge das tabelas lidas (n e m_media diferentes de `L5_faixas_lingua_sensibilidade.csv`) | só `Snakefile:41` (declara como saída) e `docs/MAPA_ETAPAS.md`/L90 citam `L5_faixas_total_lingua`, que é outro arquivo; irmãos: 0 |
| `tables/L5_faixas_semcorr.csv` | idem `:214` (rótulo `semcorr`) | sem leitor | `git grep`: 0 hits; irmãos: 0 |
| `tables/L5_faixas_p1.csv` | idem `:214` (rótulo `p1`) | sem leitor | `git grep`: 0 hits; irmãos: 0 |
| `tables/L5_faixas_p2.csv` | idem `:214` (rótulo `p2`) | sem leitor | `git grep`: 0 hits; irmãos: 0 |
| `tables/L13/caixa_gamma.csv` | `src/derretimento_basal/caixa_aterramento.py:247` | sem leitor neste repositório | `git grep`: só o gravador; irmãos: só `thwaites-dynamic-thinning/arquivo/` (gerador e doc arquivados) |
| `figures/melt_alternative_methods_preview.png` | `figures/lib/style_earthsci.R:242` | só pré-visualização, sem leitor | `git grep` do nome: 0; irmãos: 0 |
| `figures/melt_periods_2026_preview.png` | idem `:242` | idem | idem |
| `figures/tongue_melt_periods_preview.png` | idem `:242` | idem | idem |
| `figures/tongue_melt_preview.png` | idem `:242` | idem | idem |

O site (`docs/source/`) não referencia nenhum destes arquivos.
