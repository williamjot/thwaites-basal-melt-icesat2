# Origem dos arquivos de `resources/`

| Arquivo | Origem | SHA-256 |
|---|---|---|
| `caixa_porta_medida_resumo.csv` | `thwaites-dynamic-thinning/arquivo/tabelas/caixa_porta_medida_resumo.csv`, commit do irmão `2cfca43483d6a5d61841684f013c42366062c9cc` (última alteração do arquivo no irmão: `8b8f37a115546646d757a3d8f31313e06db9b8af`). Cópia byte a byte. Lido por L08 (`comparar_metodos_derretimento.py`), que antes o lia de `<project_dir>/outputs/tables/`, caminho que não existe mais no irmão. | `03027fae6f4e04e001a1e4cd7418413c8e688378c161af19dfcc35f9f4dc85a6` |
| `relevo_1km.csv` | relevo sombreado sob os mapas (já existia aqui) | não anotado |

## Manifesto das cópias (`MANIFESTO.csv`)

`resources/MANIFESTO.csv` lista, uma linha por arquivo, todas as cópias vindas do irmão
(`thwaites-dynamic-thinning`, commit `2cfca43483d6a5d61841684f013c42366062c9cc`) ou de `LINGUA/`
(pasta antiga): `relevo_1km.csv`, `caixa_porta_medida_resumo.csv`, `porta_mar_dH.csv`,
`meng_teis_*.pdf` e `lingua_*.csv`. Colunas: `arquivo` (caminho neste repositório), `origem`,
`sha1` (bytes do arquivo de origem; no Windows os CSV de origem têm fim de linha CRLF), `sha1_git`
(bytes como o git guarda aqui, fim de linha LF; para PDF é igual a `sha1`), `data` (última
alteração do arquivo na origem: data do último commit no irmão, ou data de modificação em
`LINGUA/`) e `script_produtor_na_origem`. Os `lingua_*.csv` não têm script gravador em `LINGUA/`.
