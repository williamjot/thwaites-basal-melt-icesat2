# Regras para agentes neste repositório

Este arquivo vale para qualquer agente de IA que trabalhe aqui (Claude, Gemini ou outro) e para
pessoas. `CLAUDE.md` e `GEMINI.md` só apontam para ele: mude as regras **aqui**, nunca lá.

As regras gerais (seções 2, 3, 5 e 6) vêm do `AGENTS.md` do repositório irmão
`thwaites-dynamic-thinning`, com o mínimo de adaptação. As seções 1, 4 e 7 são deste repositório.

Tudo o que um agente fizer precisa poder ser explicado a uma banca: o que mudou, por quê e como
foi conferido.

## 1. O projeto em uma frase

Derretimento basal lagrangiano, medido com o ICESat-2, perto da linha de aterramento da Geleira
Thwaites (tronco e Thwaites Eastern Ice Shelf, TEIS), de 2019 a 2026, com uma caixa de fluxo
euleriana (L13) como controle independente. Descrição em `README.md`; método em
`docs/metodos/metodos.md`; critérios escritos antes de cada teste em `docs/preregistration.md`.

## 2. Como se comportar

- **Responda e escreva em português.** Código, comentários, docstrings, documentos e mensagens
  de commit também.
- **Não assuma produto, variável ou caminho de dado.** Antes de mudar qualquer coisa ligada a
  download, extração ou parâmetro de processamento (ATL03, ATL06, ATL15, qual campo, qual
  arquivo), pergunte. Confirmar é melhor que adivinhar.
- **Classifique toda proposta** antes de agir:
  - (a) análise adicional sobre tabelas já existentes;
  - (b) reprocessamento de dados já baixados;
  - (c) dado novo.
- **Avaliação crítica sem amenizar.** Se um script é frágil, desorganizado ou não sustenta uma
  conclusão publicável, diga isso e diga o risco concreto: reprodutibilidade, erro sistemático,
  argumento que não passaria numa revisão. "Já funciona" não é "está correto".
- **Nenhum trabalho anterior é âncora** (nem o artigo SimBGf de 2026 nem Meng et al. 2025, cujo
  método a réplica do irmão reproduz): nenhum parâmetro ou resultado se justifica por "foi o
  que o artigo fez". Cada escolha se justifica pelo próprio mérito, de
  preferência por avaliação empírica (validação cruzada, teste de sensibilidade).
- **Nunca esconda limitação conhecida.** As limitações estão em "Known limitations" do
  `README.md` e em `docs/metodos/metodos.md`. Cite-as quando o resultado em discussão depender
  delas.

## 3. Regras invioláveis

1. **Nenhum resultado muda em silêncio.** Toda divergência entre texto, tabela e código é
   listada explicitamente. Se um número do texto (`README.md`, `Report/relatorio.tex`,
   `docs/metodos/metodos.md`) não bate com `results/tables/`, relate; não corrija o texto nem a
   tabela sem autorização.
2. **Nenhum número entra no texto sem tabela de origem.** Todo valor citado no texto vem de um
   CSV versionado em `results/tables/` (e dos CSVs que vierem a ser criados na Fase 2, para os
   números que hoje não têm tabela) ou de `config/`. Um teste de integridade deve conferir isso,
   **mas esse teste ainda não existe aqui**: `tests/` tem só `test_layout.py`, que confere
   organização, não números. O teste de integridade (com `tests/afirmacoes.csv`) é tarefa da
   Fase 2 (ver `docs/PLANO_REVISAO.md`). Até lá, a conferência é manual e vai descrita no PR.
3. **O `.h5` bruto nunca fica em disco.** A aquisição do ATL06 é feita no repositório irmão
   (`data/atl06_plataforma`); **aqui não se baixa `.h5`**. Se algum dia este repositório baixar,
   vale a mesma regra do irmão: busca de metadados primeiro; depois um grânulo por vez, baixando
   para pasta temporária, extraindo só as variáveis necessárias, gravando o produto leve e
   apagando o bruto num bloco `finally`; nunca baixar o lote inteiro antes de processar.
4. **Decisões científicas são do autor.** Mudança de método, de parâmetro ou de afirmação do
   texto vira pergunta, com as opções e o efeito de cada uma. A lista das decisões abertas sai
   da Fase 1; até lá, não presuma quais são.
5. **Nada de segredo no git.** `.netrc`, tokens e credenciais do Earthdata ficam fora.

## 4. Como o repositório está organizado

### 4a. Estrutura atual

Conferida em 2026-12-13 no branch `williamjot/fase0-agents` (cópia do branch
`williamjot/revisao-cientifica-derretimento-basal`).

```
workflow/           etapas da análise, um script por etapa; os nomes ainda estão em inglês
  01_preprocessing/       L02, L06a, L10
  02_hydrostatic_error/   L03, L03b
  03_basal_melt/          L05, L05c, L08, L09, L11
  04_flux_box/            L13
src/tbm/            paths.py (caminhos), steps.py (load_step, load_external)
results/            tables/ (CSV de resultados), figure_data/ (CSV lidos pelas figuras), figures/
figures/            basal_melt/ (scripts R e report_figures.py), lib/ (estilo), run_all.sh
docs/               decisions.md, preregistration.md, script_index.csv, metodos/metodos.md
Report/             relatorio.tex, relatorio.pdf e figuras/ (relatório técnico)
notebooks/          cadernos 00–07 sobre as tabelas reais; estudo/ (trilha de exercícios)
resources/          relevo_1km.csv (relevo sombreado sob os mapas)
tests/              test_layout.py
config/             paths.example.yaml (copiar para paths.yaml, não versionado)
```

Fatos que condicionam qualquer mudança:

- **Dependência do repositório irmão.** `src/tbm/paths.py:41` lê `project_dir`
  (= `thwaites-dynamic-thinning`, via `config/paths.yaml` ou a variável `PROJECT_DIR`). Dois
  scripts carregam código dele com `load_external`: L03 (`40_meng_replica`) e L13
  (`28b_caixa_aterramento`) (`workflow/02_hydrostatic_error/L03_hydrostatic_error.py:33`,
  `workflow/04_flux_box/L13_flux_gate_subboxes.py:24`). `load_external` acha o arquivo pelo
  nome (`src/tbm/steps.py:50-56`). **Hoje L03 e L13 não acham o código externo.** Esses scripts
  já foram renomeados e movidos no irmão: a busca
  `find "<THWAITES-PROJECT>" \( -name "40_meng_replica*.py" -o -name "28b_caixa_aterramento*.py" \) -not -path "*/__pycache__/*"`
  (feita em 2026-12-13) não devolve nada, e os arquivos estão em
  `thwaites-dynamic-thinning/arquivo/experimentos/derretimento_basal/replicar_meng2025.py` e
  `thwaites-dynamic-thinning/arquivo/experimentos/linha_aterramento/balancear_caixa_aterramento.py`.
  `load_external` levanta `FileNotFoundError` (`src/tbm/steps.py:55-56`), então L03 e L13 não
  rodam. A confirmação completa e as opções de correção vêm da tarefa I2b.
- **Histórico do git.** O branch `williamjot/revisao-cientifica-derretimento-basal` e este não
  têm ancestral comum com `main` (`git merge-base HEAD main` sai com código 1; são 8 commits
  contra 4, com as mesmas mensagens e hashes diferentes). O autor decidiu que a revisão parte
  deste branch; antes de qualquer PR, ele reconcilia o `main`.
- **Etapas se chamam pelo identificador.** `load_step("L5")` acha `workflow/*/L05_*.py`
  (`src/tbm/steps.py:30-39`; a busca é a do `glob` na linha 35). Hoje o identificador faz parte do nome do arquivo; tirar o número
  do nome exige mudar `steps.py` e `tests/test_layout.py`.
- **Dados grandes ficam fora do repositório** (`lingua_data`, `project_dir`, `workspace_dir`,
  em `config/paths.yaml`; `src/tbm/paths.py:38-42`). Nada aqui roda sem essas pastas.
- **Cada script abre com um cabeçalho** que inclui a linha `Run (from the repository root):`,
  exigida por `tests/test_layout.py` (`test_headers_have_run_line`).
- **Não há `Snakefile`, nem `config/<pasta>.yaml`, nem `docs/MAPA_ETAPAS.md`.** A ordem de
  execução está na tabela "Workflow" do `README.md`, e a correspondência entre nomes antigos e
  atuais em `docs/script_index.csv`.
- **Os identificadores não são contínuos.** Os scripts têm L02, L03, L03b, L05, L05c, L06a, L08,
  L09, L10, L11 e L13. L01 é o inventário de dados (`docs/preregistration.md:9`) e L04 é um
  estágio dentro de `L05` (`L05_tongue_basal_melt.py:39`). Os identificadores aparecem em
  `docs/preregistration.md`, em `docs/decisions.md`, nos nomes das tabelas e nos cadernos;
  preserve-os.
- **`results/figure_data/lingua_*.csv` não são gerados por nenhum script** (limitação declarada
  no `README.md`). Nenhum arquivo de `results/` é apagado ou regenerado sem pedido.

### 4b. Arquitetura-alvo (PROPOSTA a aprovar pelo autor na Fase 2)

Nada desta subseção está feita nem aprovado em seus detalhes. A única decisão já tomada pelo
autor: **código, comentários, docstrings e nomes em português**, com nomes e pastas inspirados
no repositório irmão. O resto é proposta.

Regras de organização propostas (as mesmas do irmão):

- **Script = orquestração.** Nenhum script importa outro; código compartilhado vai para a
  biblioteca em `src/<pacote>/`. (Hoje as etapas se importam entre si por `load_step`; essa
  mudança é a mais cara e pode ficar para depois dos nomes.)
- **Nome = verbo no infinitivo + objeto**, sem número.
- **Parâmetros em `config/<pasta>.yaml`**, uma seção por script.
- **Todo script começa com um docstring**: método, entradas, saídas, uso.
- **`Snakefile`** com a ordem e as dependências; **`docs/DECISOES.md`**; **`docs/MAPA_ETAPAS.md`**
  (aí os identificadores L02…L13 são preservados, ligando cada nome novo ao antigo);
  **testes de organização e de integridade**.

Nome do pacote (decisão do autor): **A)** `derretimento_basal`; **B)** `thwaites_derretimento`
(paralelo a `thwaites_dyn` do irmão). Hoje é `tbm`.

Correspondência proposta, nome atual → nome-alvo (os nomes-alvo são sugestões):

| Id | Atual | Alvo proposto |
|---|---|---|
| L02 | `01_preprocessing/L02_coherent_ice_mask.py` | `preparo/mascarar_gelo_coerente.py` |
| L06a | `01_preprocessing/L06a_atl06_base.py` | `preparo/montar_base_atl06.py` |
| L10 | `01_preprocessing/L10_thickness_base_2026.py` | `preparo/montar_base_espessura.py` |
| L03 | `02_hydrostatic_error/L03_hydrostatic_error.py` | `erro_hidrostatico/avaliar_erro_hidrostatico.py` |
| L03b | `02_hydrostatic_error/L03b_hydrostatic_error_coherent.py` | `erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py` |
| L05 | `03_basal_melt/L05_tongue_basal_melt.py` | `derretimento/estimar_derretimento_lingua.py` |
| L05c | `03_basal_melt/L05c_melt_by_period_origin.py` | `derretimento/estimar_derretimento_origem_periodo.py` |
| L08 | `03_basal_melt/L08_melt_alternative_methods.py` | `derretimento/comparar_metodos_derretimento.py` |
| L09 | `03_basal_melt/L09_grounding_line_crossing.py` | `derretimento/cruzar_linha_aterramento.py` |
| L11 | `03_basal_melt/L11_melt_by_period.py` | `derretimento/estimar_derretimento_por_periodo.py` |
| L13 | `04_flux_box/L13_flux_gate_subboxes.py` | `caixa_fluxo/dividir_caixa_fluxo.py` |

| Atual | Alvo proposto |
|---|---|
| `workflow/` | `scripts/` (pastas temáticas acima) — ou manter `workflow/`, por convenção do Snakemake |
| `src/tbm/` | `src/<pacote>/` |
| `results/tables`, `figure_data`, `figures` | `resultados/tabelas`, `dados_figuras`, `figuras` — ou manter `results/` |
| `figures/` | `figuras/` |
| `Report/` | `relatorio/` |
| `docs/decisions.md`, `docs/preregistration.md`, `docs/script_index.csv` | `docs/DECISOES.md`, `docs/PRE_REGISTRO.md`, absorvido por `docs/MAPA_ETAPAS.md` |
| `docs/metodos/metodos.md`, `notebooks/`, `resources/`, `tests/` | sem mudança de lugar |

Ressalvas já conhecidas (para o autor pesar): renomear `results/tables` muda o caminho citado
no texto, nos cadernos e nos scripts R; `docs/decisions.md` é cópia do registro compartilhado
com `thwaites-melange-crevasses` (cabeçalho do arquivo), então renomear exige coordenar os três
repositórios; o repositório `thwaites-melange-crevasses` lê L02, L06a e L10 daqui
(`README.md:13`).

## 5. Trabalho com vários agentes (Orca)

- **Uma tarefa = um branch = um pull request.** A tarefa tem identificador (ver
  `docs/PLANO_REVISAO.md`), escopo fechado e lista dos arquivos que pode tocar.
- **Dois agentes nunca editam os mesmos arquivos ao mesmo tempo.** Em paralelo, só tarefas com
  arquivos disjuntos, como pastas diferentes ou repositórios diferentes.
- **Quem escreve não revisa.** O PR de um modelo é revisado pelo outro; a divergência entre eles
  fica registrada no PR e, se for científica, vai para o autor como pergunta (regra 3.4).
- **Nenhum agente faz merge nem push para `main`.** O merge é sempre do autor.
- **Agente que só lê não escreve.** Tarefas de inventário e revisão não alteram arquivos; o
  resultado delas é um relatório.
- **Ficou fora do escopo, vira nota no PR**, não mudança escondida no mesmo commit.

## 6. Quando uma tarefa está pronta

- [ ] `pytest` passa. Hoje não há xfail registrado; se surgir, cada um leva o código da
      divergência (DIV-xx).
- [ ] Nenhum arquivo de `results/tables/` mudou, ou cada mudança está explicada no PR com a
      causa.
- [ ] Se tocou LaTeX (`Report/relatorio.tex`): compila sem referência ou citação indefinida e sem
      linha passando da margem. O arquivo usa `pdflatex` (`\documentclass{article}` com
      `inputenc`); confirme o motor antes de compilar.
- [ ] Mudança de método ou de organização registrada no registro de decisões (hoje
      `docs/decisions.md`; a regra de numeração fica para a Fase 2), com o porquê.
- [ ] A descrição do PR diz:
  - o que mudou;
  - por quê;
  - a classificação (a/b/c);
  - como foi conferido;
  - o que ficou em aberto.

## 7. Comandos que funcionam hoje

Todos a partir da raiz do repositório. Não há `Snakefile`, nem `pip install -e .` (não existe
`pyproject.toml` nem `setup.py`): `tests/test_layout.py` põe `src/` no `sys.path` sozinho.

```
conda env create -f environment.yml          # cria o ambiente thwaites-basal-melt
cp config/paths.example.yaml config/paths.yaml   # depois edite as três pastas
PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider tests   # testes de organização (4 testes)
bash figures/run_all.sh                      # renderiza as figuras R em results/figures (precisa de R)
python figures/basal_melt/report_figures.py  # figuras rel_*.pdf em results/figures, com cópia em Report/figuras (lê só results/)
python workflow/<pasta>/<etapa>.py           # cada etapa (comando exato no cabeçalho); NÃO funciona hoje para L03 e L13: o código externo foi movido no irmão (ver 4a)
```

A etapa L13 roda com `CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50` (`README.md:73`). Rodar qualquer
etapa exige as pastas de dados do `config/paths.yaml` e o repositório irmão em `project_dir`;
`pytest` e a leitura dos CSVs não exigem.
