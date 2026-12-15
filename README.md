# thwaites-basal-melt-icesat2

Código e tabelas de resultado de uma estimativa, com o ICESat-2, do derretimento basal perto da
linha de aterramento da Geleira Thwaites (Antártica Ocidental), de 2019 a 2026. A estimativa cobre
o tronco principal e a Thwaites Eastern Ice Shelf (TEIS) até 20 km a jusante da linha de
aterramento, só em gelo ainda coerente (não mélange).

O derretimento é calculado em referencial lagrangiano. O bordo livre do ATL06 vira espessura
hidrostática, as parcelas são advectadas com a velocidade do ITS_LIVE, e a variação de espessura
ao longo de cada parcela é combinada com a divergência do fluxo e o balanço de massa de superfície:

m = SMB/ρi − DH/Dt − H ∇·v

Uma caixa de fluxo euleriana no tronco (L13) serve de controle independente.

Todo teste foi escrito em `docs/PRE_REGISTRO.md` antes de ser rodado. Teste que falhou aparece
como falho.

A análise de mélange, fendas e mecânica da plataforma da mesma área está no repositório
companheiro `thwaites-melange-crevasses`. Ele lê a máscara de gelo coerente (L02), a base ATL06
(L06a) e a base de espessura (L10) produzidas aqui.

*English summary.* Code and result tables for an ICESat-2 estimate of Lagrangian basal melt near
the grounding line of Thwaites Glacier (main trunk and Thwaites Eastern Ice Shelf, up to 20 km
downstream, coherent ice only), 2019–2026, with an Eulerian flux box on the trunk as an
independent check. Every test was pre-registered in `docs/PRE_REGISTRO.md`. Python does the
processing and statistics; R draws the figures. Comments, file names and documents are in
Portuguese. Notebooks, code walk-through and step map:
https://williamjot.github.io/thwaites-notebooks/derretimento_basal/

## Estrutura

```
thwaites-basal-melt-icesat2/
├── Snakefile                    a cadeia: cada etapa, de que etapas depende e o alvo a que pertence
├── config/                      parâmetros das etapas, um YAML por pasta de scripts; caminhos.example.yaml
├── src/derretimento_basal/      biblioteca (pip install -e .), organizada por assunto
│   ├── caminhos.py              raiz, pastas de dados e outputs/, num só lugar
│   ├── constantes.py            rho_i, rho_w, K, MDT
│   ├── config.py                leitura de config/*.yaml
│   ├── geometria/               dominio (caixa da língua), linha_aterramento (distância por ano, linha composta)
│   ├── espessura/               mascara_coerente, hidrostatica (correção de L03b), segmentos_l4
│   ├── forcantes/               velocidade (ITS_LIVE 2019–2025, divergência)
│   ├── derretimento/            origem das parcelas, advecção lagrangiana e ajustes
│   └── metodo_meng2025.py, caixa_aterramento.py, massa_*.py   copiados do irmão, corpo inalterado
├── scripts/                     cadeia principal: um script por etapa, nome = verbo + objeto
│   ├── preparo/                 mascarar_gelo_coerente, montar_base_atl06, montar_base_espessura
│   ├── erro_hidrostatico/       avaliar_erro_hidrostatico, avaliar_erro_hidrostatico_coerente
│   └── derretimento/            estimar_derretimento_lingua, estimar_derretimento_origem_periodo,
│                                cruzar_linha_aterramento, estimar_derretimento_por_periodo
├── analises/
│   └── verificacao_independente/   comparar_metodos_derretimento (L08), dividir_caixa_fluxo (L13)
├── figuras/
│   ├── dados/                   exportar_tabelas_derivadas (Python → CSV lidos pelas figuras)
│   ├── artigo/                  uma figura por script R (fig1 … fig4)
│   ├── relatorio/               desenhar_figuras_relatorio (figuras rel_*.pdf do relatório)
│   └── lib/                     comum.R (caminhos), estilo e mapas (R)
├── outputs/                     tables/ (resultados, versionados) e figures/ (dados/, artigo/, relatorio/)
├── tests/                       regras da organização, integridade número × tabela, cópias do irmão (pytest)
├── notebooks/                   tutoriais dos métodos (00–11) e trilha de estudo
├── docs/                        PRE_REGISTRO.md, DECISOES.md, MAPA_ETAPAS.md, metodos/, relatorio/, redirecionar_site.py
├── recursos/                    relevo sob os mapas e arquivos copiados do irmão (MANIFESTO.csv, ORIGEM.md)
└── arquivo/                     saídas antigas sem leitor e o registro de decisões compartilhado até D46
```

Os dados de entrada e as saídas grandes ficam fora do repositório, em três pastas definidas em
`config/caminhos.yaml`: `lingua_data` (saídas intermediárias desta análise), `project_dir` (o
repositório irmão `thwaites-dynamic-thinning`, lido só por dados) e `workspace_dir` (radar,
linha InSAR, marés). `logs/` não é versionado.

### Regras da organização

As mesmas do repositório irmão; `tests/test_organizacao.py` confere todas.

- **Script = orquestração.** Cada script lê parâmetros, chama funções e grava saídas. Nenhum
  script importa outro: o que é usado por mais de um vai para `src/derretimento_basal/`.
- **Nome = verbo + objeto, sem número.** A ordem de execução não está no nome: está no
  `Snakefile`, que declara de que etapas cada uma depende.
- **Identificadores do pré-registro.** `docs/PRE_REGISTRO.md`, `docs/DECISOES.md`, os nomes das
  tabelas (`L5_faixas.csv`, `L11_faixas.csv`…) e os cadernos usam os identificadores L02…L13. A
  correspondência com os scripts está em `docs/MAPA_ETAPAS.md` e num comentário de cada etapa do
  `Snakefile`.
- **Parâmetros em `config/`.** Os limiares ficam em `config/<pasta>.yaml`, numa seção com o nome
  do script e o mesmo nome de constante do código. Valores usados por mais de um script ficam na
  seção `compartilhados`. Constantes físicas ficam em `derretimento_basal.constantes`.
- **Cabeçalho.** Cada script começa com um docstring que diz o método, as entradas, as saídas, os
  critérios pré-registrados e o uso.

## Etapas

| Id | Script | Papel |
|---|---|---|
| L02 | `scripts/preparo/mascarar_gelo_coerente.py` | Máscara de gelo coerente na língua, por data (células de 1 km por ciclo do ICESat-2) |
| L06a | `scripts/preparo/montar_base_atl06.py` | Tabela-base ATL06 r007 da caixa da língua, 2018–2026 |
| L03 | `scripts/erro_hidrostatico/avaliar_erro_hidrostatico.py` | Espessura hidrostática contra o radar MCoRDS, 2009–2018, em função da distância à linha de aterramento |
| L03b | `scripts/erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py` | O mesmo, só em gelo coerente; dá a correção de espessura usada depois |
| L05 | `scripts/derretimento/estimar_derretimento_lingua.py` | Espessura (L04) e derretimento lagrangiano 2019–2024 |
| L05c | `scripts/derretimento/estimar_derretimento_origem_periodo.py` | Derretimento por período, com a origem das parcelas no início de cada período |
| L09 | `scripts/derretimento/cruzar_linha_aterramento.py` | Parcelas que cruzam a linha de aterramento em 2019–2024 |
| L10 | `scripts/preparo/montar_base_espessura.py` | Base de espessura 2019.0–2026.72 com linha de aterramento composta por ano |
| L11 | `scripts/derretimento/estimar_derretimento_por_periodo.py` | Derretimento por período 2019–2026 e mudança detectável entre períodos |
| L08 | `analises/verificacao_independente/comparar_metodos_derretimento.py` | Curva exponencial de derretimento e caixa euleriana, contra o resultado lagrangiano |
| L13 | `analises/verificacao_independente/dividir_caixa_fluxo.py` | Caixa de fluxo do tronco dividida em sub-caixas apoiada e de linha de aterramento |
| L90 | `figuras/dados/exportar_tabelas_derivadas.py` | Tabelas derivadas e dados de figura que antes não tinham script (não é etapa pré-registrada) |

Duas etapas usavam código do projeto irmão de escala de bacia; agora o importam de cópias
versionadas aqui, com o corpo das funções inalterado (hashes AST em `tests/hashes_ast_origem.csv`):

| Etapa | Módulo em `src/derretimento_basal/` | Copiado do irmão |
|---|---|---|
| L03 (e toda etapa que usa `meng`) | `metodo_meng2025.py`: reprodução direta do método de Meng et al. (2025, ERL 20, 084016, doi:10.1088/1748-9326/ade729) | `comum/meng2025.py` |
| L13 | `caixa_aterramento.py` (balanço por porta de fluxo; não é Meng), com `massa_firn_gia.py` e `massa_entrada_saida.py` | `balancear_caixa_aterramento.py`, `comum/caixa_aterramento.py`, `thwaites_dyn.massa` |

## Figuras

| Figura | Script | Dados |
|---|---|---|
| Fig. 1, derretimento da língua (mapa e faixas) | `figuras/artigo/fig1_derretimento_lingua.R` | L02, L05 |
| Fig. 2, derretimento por período, origem no início do período | `figuras/artigo/fig2_derretimento_periodos.R` | L05c |
| Fig. 3, métodos alternativos (curva e caixa de fluxo) | `figuras/artigo/fig3_metodos_alternativos.R` | L08 |
| Fig. 4, derretimento por período 2019–2026 | `figuras/artigo/fig4_derretimento_periodos_2026.R` | L11 |
| Figuras do relatório (`rel_*.pdf`) | `figuras/relatorio/desenhar_figuras_relatorio.py` | `outputs/tables`, `outputs/figures/dados` |

Cada figura do artigo grava `outputs/figures/artigo/FigN.pdf`; as do relatório vão para
`outputs/figures/relatorio/`, com cópia em `docs/relatorio/figuras/`.

## Como reproduzir

Ambiente Python (3.11), Snakemake e a lista de pacotes R (4.6) em `environment.yml`.

```bash
conda env create -f environment.yml      # instala também o pacote derretimento_basal (pip install -e .)
conda activate thwaites-basal-melt
cp config/caminhos.example.yaml config/caminhos.yaml   # depois edite as três pastas

snakemake -c1                       # alvo padrão: cadeia principal (L02 … L11)
snakemake -c1 analises              # verificação independente (L08, L13)
snakemake -c1 figuras               # L90, figuras do artigo (R) e do relatório
snakemake -c1 tudo                  # tudo

pytest                              # organização, integridade número × tabela, cópias do irmão
```

O Snakefile roda uma etapa de novo quando o conteúdo do script, do seu YAML em `config/` ou de uma
etapa de que ela depende mudou. `snakemake -n <alvo>` mostra o que rodaria, sem rodar;
`snakemake -c1 --forcerun <etapa>` refaz a partir de uma etapa (por exemplo, depois de mudar
`src/`). A conclusão de cada etapa fica em `logs/etapas/<etapa>.ok` e a saída do script em
`logs/etapas/<etapa>.log`.

**Primeira vez numa máquina que já tem os resultados.** Marque as etapas como feitas:
`python scripts/marcar_etapas_feitas.py` (depois, `snakemake -n tudo` deve dizer "Nothing to be
done").

**Uma etapa só.** Cada script roda sozinho da raiz (`python scripts/<pasta>/<script>.py`; o
comando exato está no cabeçalho). L13 roda com `CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50`, que o
`Snakefile` define. L05 também foi rodado com `--periodo`, `--rotulo` e `--sem-correcao` para as
tabelas da língua que L90 lê; essas execuções não estão no `Snakefile`.

**R no Windows.** Se o `Rscript` não estiver no PATH, defina `RSCRIPT`.

## Resultados em resumo

Valores em m/a de gelo, ±1σ de um jackknife sobre grupos de trilhas de referência (RGT). Detalhes
e todos os testes que falharam estão em `docs/PRE_REGISTRO.md`.

| Grandeza | Valor | Etapa |
|---|---|---|
| Tronco, 0–5 km da linha de aterramento, 2019–2024 | 74 ± 7 | L09 |
| Tronco, 0–5 km, 2019.0–2026.7 (com / sem a correção de L03b) | 84 ± 8 / 78 ± 4 | L11 |
| Caixa de fluxo do tronco, 0–5 km, porta marinha medida / porta BedMachine | 86 ± 10 / 64 ± 10 | L13 |
| TEIS, 0–20 km, 2019.0–2026.7 | 10 ± 3 | L11 |
| Mudança detectada: tronco 8–20 km, 2024–26 menos 2021.5–24 | −32 ± 10 | L11 |
| Mudança detectada: TEIS 0–20 km, 2021.5–24 menos 2019–21.5 | −6 ± 2 | L11 |

As estimativas lagrangiana e da caixa de fluxo do tronco concordam quando a caixa usa a área
flutuante de cada ano (L13, T1).

## Insumos e diferenças em relação ao thwaites-dynamic-thinning

Este repositório e o irmão `thwaites-dynamic-thinning` não usam os mesmos insumos de velocidade e de firn. A diferença está declarada aqui, sem decidir qual é a correta: isso é o memorando M3-j. Prova: inventário I2b (2026-12-14), com os arquivos listados, tamanhos e datas lidos em disco.

| Insumo | Aqui (lagrangiano L03–L11) | Aqui (caixa L13) e no irmão |
|---|---|---|
| Velocidade ITS_LIVE | `velocity_itslive_annual.nc`, **120 m**, 2019-01-01 a 2025-01-01 (n = 7), pelo `Velocidade` de `metodo_meng2025.py` | `itslive_anual_480m.nc`, **480 m**, 2018 a 2025 (n = 8), produzido pelo irmão (`baixar_auxiliares.itslive(fator=4)`) |
| Firn (FAC) | **IMAU-FDM** 2018–2023 (L03, L05, L05c, L08, L09); IMAU-FDM emendado com GEMB em L10 e L11 | **GEMB** (`gemb_fac_dominio.nc`) |
| SMB | RACMO 2018–2022 + GEMB 2023 em diante, com viés (`smb_e_firn`) | GEMB (`gemb_smb_dominio.nc`) |

- `gemb_fac_dominio.nc` é **o mesmo arquivo** nos dois repositórios (2017,04–2025,96, n = 108, 10 km; 7 503 746 B). L10 o lê aqui; a cadeia da caixa o lê no irmão. O `gemb_fac_2002_2025_dominio.nc` (2002–2025) só serve a uma análise de sensibilidade do irmão e não entra aqui.
- Consequência para a comparação lagrangiano × caixa (74–84 contra 64–86 m/a no tronco): a concordância mistura o erro de método com a diferença de insumos. Este texto não diz que a concordância é ou não é robusta a essa troca; essa avaliação é do memorando M3-j.
- O sistemático `SIS_K` da calibração Sentinel-1 da caixa (`config/caixa_fluxo.yaml`) depende da decisão A6, ainda aberta no irmão.

## Dados de entrada

Nenhum dado de entrada fica neste repositório. Os grânulos do ICESat-2 são baixados um por vez
(no repositório irmão), as variáveis necessárias são extraídas e o `.h5` é apagado num bloco
`finally`. Só as tabelas extraídas ficam em disco.

| Dado | Uso | Acesso |
|---|---|---|
| ICESat-2 ATL06 r007 | bordo livre, espessura, alturas das parcelas | NASA Earthdata (extratos do projeto irmão) |
| ITS_LIVE, mosaicos anuais 2019–2025 | advecção, divergência do fluxo | ITS_LIVE |
| CReSIS MCoRDS 2009–2018 | espessura de radar para o erro hidrostático (L03) | CReSIS |
| Linhas de aterramento InSAR do Mar de Amundsen (`InSAR_GL_ASE_v02.1`) | distância à linha de aterramento | arquivo local em `workspace_dir` |
| MEaSUREs Antarctic Boundaries v2 | polígonos flutuante e apoiado | NSIDC |
| IceLines | frentes de desprendimento para a máscara de gelo coerente | DLR |
| IMAU-FDM, GEMB | conteúdo de ar do firn | projeto irmão (`data/auxiliares`) |
| RACMO, GEMB | balanço de massa de superfície | projeto irmão |
| CATS2008-v2023 (pyTMD) | maré oceânica nos pontos de radar (L03) | arquivos do pyTMD em `workspace_dir` |
| BedMachine Antarctica | geometria da caixa de fluxo (L08, L09, L11, L13) | projeto irmão (`data/interim/caixa`) |

## Limitações conhecidas

- **Zona de flexão.** A espessura hidrostática não vale a menos de cerca de 3 km da linha de aterramento. As faixas abaixo de 3 km dependem da correção de L03b, calibrada nos voos de radar de 2009–2014 e validada nos de 2016–2018.
- **Último período.** Os valores de 2024–2026.7 são condicionais (L11-4). A velocidade depois de 2024 vem só do ITS_LIVE, o conteúdo de ar do firn fica constante depois de 2025.96, e uma janela mais curta muda o valor do tronco 0–5 km de 68 ± 14 para 28 ± 10 m/a.
- **Faixa 0–1 km do tronco.** Cai e se recupera entre períodos (−66 e depois +70 m/a). Passa na regra de detecção, mas não é interpretada: fica na zona de flexão e a faixa 1–2 km não mostra mudança.
- **Advecção.** Uma velocidade errada desloca as parcelas e enviesa o ajuste da variação de espessura; a velocidade do Sentinel-1 só foi conferida num canto da TEIS.
- **Dados de figura.** `outputs/figures/dados/lingua_gl2019.csv`, `lingua_coerente_2019.csv` e `lingua_fracao_coerente.csv` foram exportados numa sessão interativa anterior; nenhum script deste repositório os grava ainda (`recursos/MANIFESTO.csv`).

## Documentação e decisões

- **Pré-registro e resultados:** [`docs/PRE_REGISTRO.md`](docs/PRE_REGISTRO.md).
- **Método:** [`docs/metodos/metodos.md`](docs/metodos/metodos.md); relatório técnico em
  [`docs/relatorio/relatorio.tex`](docs/relatorio/relatorio.tex).
- **Correspondência de etapas:** [`docs/MAPA_ETAPAS.md`](docs/MAPA_ETAPAS.md) (identificadores,
  nomes antigos, scripts atuais e de onde veio cada função da biblioteca).
- **Decisões:** [`docs/DECISOES.md`](docs/DECISOES.md) (D35–D41; novas a partir da D56), com
  ponteiro para o registro do irmão.
- **Regras para agentes e pessoas:** [`AGENTS.md`](AGENTS.md).

## Repositórios relacionados

- `thwaites-dynamic-thinning`: balanço de massa da bacia e adelgaçamento dinâmico; fornece os dados de entrada lidos por `project_dir` e o modelo desta organização.
- `thwaites-melange-crevasses`: mélange, fendas e mecânica da plataforma da mesma área. Depende deste repositório.
- `ase-basal-melt-icesat2`: derretimento basal de todas as plataformas do Mar de Amundsen por método euleriano, em escala de bacia. É uma análise separada e seus números não são usados aqui.

## Estrutura do repositório: referências seguidas

- Wilson, G. et al. (2017) Good enough practices in scientific computing. *PLoS Comput. Biol.* 13, e1005510. https://doi.org/10.1371/journal.pcbi.1005510
- Noble, W. S. (2009) A quick guide to organizing computational biology projects. *PLoS Comput. Biol.* 5, e1000424. https://doi.org/10.1371/journal.pcbi.1000424
- Snakemake, organização recomendada de um fluxo de trabalho. https://snakemake.readthedocs.io/en/stable/snakefiles/deployment.html
- Exemplo de repositório de artigo de glaciologia com um script por figura: https://github.com/sioglaciology/ice_shelf_change

## Citação e licença

Os metadados de citação estão em `CITATION.cff`. Nenhuma licença foi escolhida ainda: até que uma seja acrescentada, todos os direitos estão reservados.
