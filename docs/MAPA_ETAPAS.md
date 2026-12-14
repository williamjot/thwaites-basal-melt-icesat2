# Mapa das etapas

Correspondência entre os identificadores do pré-registro (L02…L13), os nomes antigos (em inglês,
com o identificador no nome) e os nomes novos (verbo no infinitivo + objeto, sem número). A fonte
da correspondência identificador → arquivo, para o código, é `src/derretimento_basal/mapa_etapas.py`;
`tests/test_layout.py` confere que este arquivo, o `Snakefile` e o dicionário concordam.
L90 não é etapa do pré-registro: só exporta tabelas e dados de figura que antes não tinham gravador (tarefa E3).
Os identificadores não são contínuos: L01 é o inventário de dados e L04 é um estágio dentro de L05
(`docs/preregistration.md`).

`<lingua>` = `lingua_data` e `<irmao>` = `project_dir` de `config/paths.yaml`. Entradas e saídas
vêm dos cabeçalhos dos scripts e das leituras no código; "etapa Lxx" é dependência de dado ou de
código (`load_step`). Nada aqui é uma tabela de resultado: não há número neste arquivo.

| L-id | Nome antigo | Nome novo | Pasta | Entradas | Saídas |
|---|---|---|---|---|---|
| `L02` | `L02_coherent_ice_mask.py` | `mascarar_gelo_coerente.py` | `workflow/preparo/` | ATL06 da plataforma e fronteiras MEaSUREs/IceLines (`<irmao>`) | `<lingua>/interim/L2_celulas.parquet`; `results/tables/L2_conferencia.csv`, `L2_resumo.csv` |
| `L06a` | `L06a_atl06_base.py` | `montar_base_atl06.py` | `workflow/preparo/` | `<irmao>/data/atl06_plataforma/granulos/*/ATL06_*.parquet` | `<lingua>/interim/L6a_atl06.parquet` |
| `L10` | `L10_thickness_base_2026.py` | `montar_base_espessura.py` | `workflow/preparo/` | `L6a_atl06.parquet` (etapa L06a); `L2_celulas.parquet` (etapa L02); `results/tables/L3b_curva.csv` (etapa L03b); `L4_segmentos.parquet` (etapa L05); grades FAC e velocidade; código de L05 por `load_step` | `<lingua>/interim/L10_segmentos.parquet`, `L10_celulas.parquet`; `results/tables/L10_consistencia.csv`, `L10_linha_composta.csv` |
| `L03` | `L03_hydrostatic_error.py` | `avaliar_erro_hidrostatico.py` | `workflow/erro_hidrostatico/` | radar MCoRDS, linha InSAR, marés (`workspace_dir`); módulo `metodo_meng2025` (reprodução de Meng et al. 2025) | `<lingua>/interim/L3_pontos.parquet`; `results/tables/L3_curva.csv`, `L3_validacao.csv` |
| `L03b` | `L03b_hydrostatic_error_coherent.py` | `avaliar_erro_hidrostatico_coerente.py` | `workflow/erro_hidrostatico/` | `L3_pontos.parquet` (etapa L03); código de L03 por `load_step` | `results/tables/L3b_curva.csv`, `L3b_validacao.csv` |
| `L05` | `L05_tongue_basal_melt.py` | `estimar_derretimento_lingua.py` | `workflow/derretimento/` | `L2_celulas.parquet` (etapa L02); `results/tables/L3b_curva.csv` (etapa L03b); `<irmao>/data/interim/meng_twgt/pontos_x19.parquet`; código de L02 e L03 por `load_step` | `<lingua>/interim/L4_segmentos.parquet`, `L5_celulas_<rotulo>.csv`; `results/tables/L5_faixas_<rotulo>.csv` |
| `L05c` | `L05c_melt_by_period_origin.py` | `estimar_derretimento_origem_periodo.py` | `workflow/derretimento/` | `L2_celulas.parquet` (etapa L02); código de L05 por `load_step` | `<lingua>/interim/L5c_x21.parquet`, `L5c_celulas_<p>_<corr>.csv`; `results/tables/L5c_faixas.csv`, `L5c_delta.csv` |
| `L08` | `L08_melt_alternative_methods.py` | `comparar_metodos_derretimento.py` | `workflow/derretimento/` | `L2_celulas.parquet` (etapa L02); `resources/caixa_porta_medida_resumo.csv`; `<irmao>/data/interim/caixa/geometria.nc`; código de L05c por `load_step` | `<lingua>/interim/L8_celulas_*.csv`; `results/tables/L8_curva.csv`, `L8_curva_delta.csv`, `L8_caixa.csv` |
| `L09` | `L09_grounding_line_crossing.py` | `cruzar_linha_aterramento.py` | `workflow/derretimento/` | `<irmao>/data/interim/caixa/geometria.nc`; código de L05c por `load_step` | `<lingua>/interim/L9_segmentos.parquet`, `L9_celulas_*.csv`; `results/tables/L9_faixas.csv` |
| `L11` | `L11_melt_by_period.py` | `estimar_derretimento_por_periodo.py` | `workflow/derretimento/` | `L10_segmentos.parquet`, `L10_celulas.parquet` (etapa L10); `L2_celulas.parquet` (etapa L02); `<irmao>/data/interim/caixa/geometria.nc`; código de L10 e L09 por `load_step` | `<lingua>/interim/L11_*`; `results/tables/L11_origem.csv`, `L11_faixas.csv`, `L11_delta.csv` |
| `L13` | `L13_flux_gate_subboxes.py` | `dividir_caixa_fluxo.py` | `workflow/caixa_fluxo/` | `<irmao>/data/interim/caixa/geometria.nc`, `pontos.parquet`; módulo `caixa_aterramento` (copiado do irmão) | `results/tables/L13/` (`CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50`) |
| `L90` | (não havia script) | `exportar_tabelas_derivadas.py` | `workflow/exportacao/` | `results/tables/L11_faixas.csv`, `L8_curva.csv`, `L8_caixa.csv`; `<lingua>/interim/L5_celulas_{total,semcorr}_lingua.csv`, `L5_celulas_p1.csv`, `L5_celulas_p2.csv`, `L8_celulas_total_com_g-1.csv` | `results/figure_data/L8_curva.csv`, `L8_caixa.csv`, `l11_faixas.csv`, `l8_celulas.csv`, `lingua_celulas.csv`; `results/tables/L5_faixas_total_lingua.csv`, `L5_faixas_lingua_sensibilidade.csv`, `L5b_periodos_lingua.csv` |

## Módulos copiados do repositório irmão

Corpo das funções idêntico ao da origem (hash AST em `tests/hashes_ast_origem.csv`, conferido por
`tests/test_copias_irmao.py`). Commit do irmão de onde foram copiados:
`2cfca43483d6a5d61841684f013c42366062c9cc`.

| Módulo em `src/derretimento_basal/` | Origem no irmão | Usado por |
|---|---|---|
| `metodo_meng2025.py` (reprodução direta de Meng et al. 2025) | `arquivo/experimentos/derretimento_basal/comum/meng2025.py` | L03, L03b, L05, L05c, L08, L09, L10, L11 (pelo alias `meng`) |
| `caixa_aterramento.py` (caixa euleriana; não é Meng) | `arquivo/experimentos/linha_aterramento/balancear_caixa_aterramento.py` e `comum/caixa_aterramento.py` | L13 |
| `massa_firn_gia.py`, `massa_entrada_saida.py` | `src/thwaites_dyn/massa/firn_gia.py`, `entrada_saida.py` | `caixa_aterramento.balanco` |

Arquivo de dados trazido do irmão: `resources/caixa_porta_medida_resumo.csv` (origem e SHA em
`resources/ORIGEM.md`), lido por L08.
