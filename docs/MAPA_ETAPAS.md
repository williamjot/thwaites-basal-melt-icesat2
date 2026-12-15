# Mapa das etapas

Correspondência entre os identificadores do pré-registro (L02…L13), os nomes antigos (em inglês,
com o identificador no nome), os nomes atuais (verbo no infinitivo + objeto, sem número) e a pasta
de cada script. A ordem de execução e as dependências estão no `Snakefile`, que repete o
identificador num comentário ao lado de cada etapa; `tests/test_organizacao.py` confere que este
arquivo, o `Snakefile` e as pastas concordam.

L90 não é etapa do pré-registro: só exporta tabelas e dados de figura que antes não tinham gravador
(tarefa E3). Os identificadores não são contínuos: L01 é o inventário de dados e L04 é um estágio
dentro de L05 (`docs/PRE_REGISTRO.md`).

`<lingua>` = `lingua_data` e `<irmao>` = `project_dir` de `config/caminhos.yaml`. Entradas e saídas
vêm dos cabeçalhos dos scripts e das leituras no código; "etapa Lxx" é dependência de dado. Nada
aqui é uma tabela de resultado: não há número neste arquivo.

| L-id | Nome antigo | Nome atual | Pasta | Entradas | Saídas |
|---|---|---|---|---|---|
| `L02` | `L02_coherent_ice_mask.py` | `mascarar_gelo_coerente.py` | `scripts/preparo/` | ATL06 da plataforma e fronteiras MEaSUREs/IceLines (`<irmao>`) | `<lingua>/interim/L2_celulas.parquet`; `outputs/tables/L2_conferencia.csv`, `L2_resumo.csv` |
| `L06a` | `L06a_atl06_base.py` | `montar_base_atl06.py` | `scripts/preparo/` | `<irmao>/data/atl06_plataforma/granulos/*/ATL06_*.parquet` | `<lingua>/interim/L6a_atl06.parquet` |
| `L10` | `L10_thickness_base_2026.py` | `montar_base_espessura.py` | `scripts/preparo/` | `L6a_atl06.parquet` (etapa L06a); `outputs/tables/L3b_curva.csv` (etapa L03b); `L4_segmentos.parquet` (etapa L05); grades FAC e velocidade | `<lingua>/interim/L10_segmentos.parquet`, `L10_celulas.parquet`, `L10_linhas_compostas.npz`; `outputs/tables/L10_consistencia.csv` |
| `L03` | `L03_hydrostatic_error.py` | `avaliar_erro_hidrostatico.py` | `scripts/erro_hidrostatico/` | radar MCoRDS, linha InSAR, marés (`workspace_dir`); módulo `metodo_meng2025` (reprodução de Meng et al. 2025) | `<lingua>/interim/L3_pontos.parquet`; `outputs/tables/L3_curva.csv`, `L3_validacao.csv` |
| `L03b` | `L03b_hydrostatic_error_coherent.py` | `avaliar_erro_hidrostatico_coerente.py` | `scripts/erro_hidrostatico/` | `L3_pontos.parquet` (etapa L03) | `<lingua>/interim/L3b_pontos.parquet`; `outputs/tables/L3b_curva.csv`, `L3b_validacao.csv` |
| `L05` | `L05_tongue_basal_melt.py` | `estimar_derretimento_lingua.py` | `scripts/derretimento/` | `L2_celulas.parquet` (etapa L02); `outputs/tables/L3b_curva.csv` (etapa L03b); `<irmao>/data/interim/meng_twgt/pontos_x19.parquet` | `<lingua>/interim/L4_segmentos.parquet`, `L5_celulas_<rotulo>.csv`; `outputs/tables/L5_faixas_<rotulo>.csv` |
| `L05c` | `L05c_melt_by_period_origin.py` | `estimar_derretimento_origem_periodo.py` | `scripts/derretimento/` | `L2_celulas.parquet` (etapa L02); `L4_segmentos.parquet` (etapa L05) | `<lingua>/interim/L5c_x21.parquet`, `L5c_celulas_<p>_<corr>.csv`; `outputs/tables/L5c_faixas.csv`, `L5c_delta.csv` |
| `L09` | `L09_grounding_line_crossing.py` | `cruzar_linha_aterramento.py` | `scripts/derretimento/` | `L2_celulas.parquet` (etapa L02); `L4_segmentos.parquet` (etapa L05); `<irmao>/data/interim/caixa/geometria.nc` | `<lingua>/interim/L9_segmentos.parquet`, `L9_celulas_*.csv`; `outputs/tables/L9_faixas.csv`, `L9_0a5km.csv` |
| `L11` | `L11_melt_by_period.py` | `estimar_derretimento_por_periodo.py` | `scripts/derretimento/` | `L10_segmentos.parquet`, `L10_celulas.parquet` (etapa L10); `L2_celulas.parquet` (etapa L02); `<irmao>/data/interim/caixa/geometria.nc` | `<lingua>/interim/L11_*`; `outputs/tables/L11_origem.csv`, `L11_faixas.csv`, `L11_delta.csv` |
| `L08` | `L08_melt_alternative_methods.py` | `comparar_metodos_derretimento.py` | `analises/verificacao_independente/` | `L2_celulas.parquet` (etapa L02); `L4_segmentos.parquet` (etapa L05); `L5c_x21.parquet` (etapa L05c); `recursos/caixa_porta_medida_resumo.csv`; `<irmao>/data/interim/caixa/geometria.nc` | `<lingua>/interim/L8_celulas_*.csv`; `outputs/tables/L8_curva.csv`, `L8_curva_delta.csv`, `L8_caixa.csv` |
| `L13` | `L13_flux_gate_subboxes.py` | `dividir_caixa_fluxo.py` | `analises/verificacao_independente/` | `<irmao>/data/interim/caixa/geometria.nc`, `pontos.parquet`; módulo `caixa_aterramento` (copiado do irmão) | `outputs/tables/L13/` (`CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50`) |
| `L90` | (não havia script) | `exportar_tabelas_derivadas.py` | `figuras/dados/` | `outputs/tables/L11_faixas.csv`, `L8_curva.csv`, `L8_caixa.csv`; `<lingua>/interim/L5_celulas_{total,semcorr}_lingua.csv`, `L5_celulas_p1.csv`, `L5_celulas_p2.csv`, `L8_celulas_total_com_g-1.csv` | `outputs/figures/dados/L8_curva.csv`, `L8_caixa.csv`, `l11_faixas.csv`, `l8_celulas.csv`, `lingua_celulas.csv`; `outputs/tables/L5_faixas_total_lingua.csv`, `L5_faixas_lingua_sensibilidade.csv`, `L5b_periodos_lingua.csv` |

As células `L5_celulas_{total,semcorr}_lingua.csv`, `L5_celulas_p1.csv` e `L5_celulas_p2.csv` que
L90 lê vêm de execuções de L05 com `--periodo`, `--rotulo` e `--sem-correcao`; o `Snakefile` só
declara a execução padrão de L05, porque os argumentos exatos dessas execuções não estão
registrados.

## Código que antes passava de uma etapa para outra

Até dezembro de 2026 as etapas reaproveitavam funções umas das outras com `load_step("L5")`, que
carregava um script dentro de outro. Essas funções estão agora em `src/derretimento_basal/`, com o
mesmo corpo (conferido por comparação de AST na reorganização), e nenhum script importa outro.

| Função | Etapa de origem | Módulo atual |
|---|---|---|
| `trechos`, `classificar`, `celulas` | L02 | `espessura/mascara_coerente.py` |
| `curva` | L03 | `espessura/hidrostatica.py` |
| correção de L03b (`correcao_hidrostatica`) | L05, L10 | `espessura/hidrostatica.py` |
| `estagio_L4`, `fac_no_tempo` | L05 | `espessura/segmentos_l4.py` |
| `distancia_por_ano` | L05 | `geometria/linha_aterramento.py` |
| `_grade_gl`, `linhas_compostas`, `distancia_composta` | L10 | `geometria/linha_aterramento.py` |
| `divergencia_grade` | L05 | `forcantes/velocidade.py` |
| `divergencia` | L05c | `forcantes/velocidade.py` |
| `vel_campos`, `usar_velocidade` | L10 | `forcantes/velocidade.py` |
| `origem_coerente` | L05 | `derretimento/origem.py` |
| `origem` | L05c | `derretimento/origem.py` |
| `FAIXAS`, `PERIODOS`, `advectar`, `posicoes`, `completar` | L05, L05c | `derretimento/lagrangiano.py` |
| `ajustar` (L05c) | L05c | `derretimento/lagrangiano.py` (`ajustar_celulas`) |
| `advectar` (L10, em blocos) | L10 | `derretimento/lagrangiano.py` (`advectar_em_blocos`) |
| `ajuste` (duração mínima) | L09 | `derretimento/lagrangiano.py` (`ajuste_plano_duracao`) |
| `BOX`, `CEL` | L02, L03, L06a | `geometria/dominio.py` |
| `K`, `RHO_I`, `MDT` | `meng.K`, `meng.RHO_I`, literais | `constantes.py` |

Duas trocas em tempo de execução continuam, agora explícitas:

- `forcantes.velocidade.usar_velocidade()` troca o campo de velocidade de `metodo_meng2025` pelo de
  2019-2025 (L10 e L11 a chamam no início). É a forma que o código copiado de Meng aceita sem mudar
  o corpo das funções.
- L11 trocava `L5.distancia_por_ano` pela distância à linha composta; agora chama
  `geometria.linha_aterramento.distancia_composta` diretamente.

## Módulos copiados do repositório irmão

Corpo das funções idêntico ao da origem (hash AST em `tests/hashes_ast_origem.csv`, conferido por
`tests/test_copias_irmao.py`). Commit do irmão de onde foram copiados:
`2cfca43483d6a5d61841684f013c42366062c9cc`. Ficam na raiz do pacote, com os nomes de arquivo que o
teste de hash usa.

| Módulo em `src/derretimento_basal/` | Origem no irmão | Usado por |
|---|---|---|
| `metodo_meng2025.py` (reprodução direta de Meng et al. 2025) | `arquivo/experimentos/derretimento_basal/comum/meng2025.py` | L03, L03b, L05, L05c, L08, L09, L10, L11 (pelo alias `meng`) |
| `caixa_aterramento.py` (caixa euleriana; não é Meng) | `arquivo/experimentos/linha_aterramento/balancear_caixa_aterramento.py` e `comum/caixa_aterramento.py` | L13 |
| `massa_firn_gia.py`, `massa_entrada_saida.py` | `src/thwaites_dyn/massa/firn_gia.py`, `entrada_saida.py` | `caixa_aterramento.balanco` |

Arquivo de dados trazido do irmão: `recursos/caixa_porta_medida_resumo.csv` (origem e SHA em
`recursos/ORIGEM.md`), lido por L08.
