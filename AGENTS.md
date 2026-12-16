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
euleriana como verificação independente. Descrição em `README.md`; método em
`docs/metodos/metodos.md`; cada escolha do método e o porquê em `docs/ESCOLHAS.md`.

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
- **Nenhum trabalho anterior é âncora.** Nenhum parâmetro ou resultado se justifica por "foi o
  que um artigo fez". Cada escolha se justifica pelo próprio mérito, de preferência por avaliação
  empírica (validação cruzada, teste de sensibilidade). Trabalhos publicados entram como citação
  do método e como comparação de resultado, não como inspiração de script.
- **Documentos descrevem o projeto como ele é.** Nada de histórico, fases, datas de decisão ou
  identificadores de etapa nos textos, no código ou nos nomes de arquivo; o histórico está
  no git.
- **Nunca esconda limitação conhecida.** As limitações estão em "Limitações conhecidas" do
  `README.md` e em `docs/metodos/metodos.md`. Cite-as quando o resultado em discussão depender
  delas.

## 3. Regras invioláveis

1. **Nenhum resultado muda em silêncio.** Toda divergência entre texto, tabela e código é
   listada explicitamente. Se um número do texto (`README.md`, `docs/relatorio/relatorio.tex`,
   `docs/metodos/metodos.md`) não bate com `outputs/tables/`, relate; não corrija o texto nem a
   tabela sem autorização.
2. **Nenhum número entra no texto sem tabela de origem.** Todo valor citado no texto vem de um
   CSV versionado em `outputs/tables/` (ou, enquanto não houver tabela, de
   `outputs/figures/dados/`) ou de `config/`. `tests/test_integridade_documentos.py` confere cada
   número listado em `tests/afirmacoes.csv`; número novo no texto entra também nesse CSV.
3. **O `.h5` bruto nunca fica em disco.** A aquisição do ATL06 é feita no repositório irmão
   (`data/atl06_plataforma`); **aqui não se baixa `.h5`**. Se algum dia este repositório baixar,
   vale a mesma regra do irmão: busca de metadados primeiro; depois um grânulo por vez, baixando
   para pasta temporária, extraindo só as variáveis necessárias, gravando o produto leve e
   apagando o bruto num bloco `finally`; nunca baixar o lote inteiro antes de processar.
4. **Decisões científicas são do autor.** Mudança de método, de parâmetro ou de afirmação do
   texto vira pergunta, com as opções e o efeito de cada uma. As que estão em aberto ficam na
   seção "Em aberto" de `docs/ESCOLHAS.md`.
5. **Nada de segredo no git.** `.netrc`, tokens e credenciais do Earthdata ficam fora.

## 4. Como o repositório está organizado

O modelo é o do repositório irmão `thwaites-dynamic-thinning`: mesma divisão de pastas, nomes,
cabeçalhos, `config/<pasta>.yaml`, `Snakefile` com marcas e testes de organização.

### 4a. Estrutura

```
scripts/            cadeia principal, um script por etapa (verbo + objeto, sem número)
  preparo/                mascarar_gelo_coerente, montar_base_atl06, montar_base_espessura
  erro_hidrostatico/      avaliar_erro_hidrostatico, avaliar_erro_hidrostatico_coerente
  derretimento/           estimar_derretimento_lingua, estimar_derretimento_origem_periodo,
                          cruzar_linha_aterramento, estimar_derretimento_por_periodo
  marcar_etapas_feitas.py marca como feitas as etapas cujas saídas já existem
analises/
  verificacao_independente/   comparar_metodos_derretimento (curva m(d) e caixa por setor),
                              dividir_caixa_fluxo (sub-caixas da caixa de fluxo)
src/derretimento_basal/   biblioteca: caminhos.py, config.py, constantes.py,
                          geometria/ (domínio, linha de aterramento), espessura/ (máscara coerente,
                          correção hidrostática, segmentos), forcantes/ (velocidade),
                          derretimento/ (origem, advecção lagrangiana, ajustes),
                          e o código copiado do irmão (raiz do pacote): nucleo_lagrangiano.py,
                          caixa_aterramento.py, massa_firn_gia.py, massa_entrada_saida.py
config/             preparo.yaml, erro_hidrostatico.yaml, derretimento.yaml,
                    verificacao_independente.yaml, caixa_fluxo.yaml (lido pelo módulo copiado),
                    caminhos.example.yaml (copiar para caminhos.yaml, não versionado)
figuras/            dados/ (exportar_tabelas_derivadas.py), artigo/ (fig1..fig4 em R),
                    relatorio/ (desenhar_figuras_relatorio.py), lib/ (comum.R, estilo, mapas)
outputs/            tables/ (CSV de resultados; caixa_fluxo/), figures/dados/ (CSV lidos pelas figuras),
                    figures/artigo/ (Fig1..Fig4.pdf), figures/relatorio/ (rel_*.pdf)
docs/               ESCOLHAS.md, metodos/metodos.md, relatorio/ (relatorio.tex, .pdf, figuras/),
                    redirecionar_site.py (o site é o portal thwaites-notebooks)
notebooks/          cadernos 00–11 sobre as tabelas reais; estudo/ (trilha de exercícios)
recursos/           relevo_1km.csv, caixa_porta_medida_resumo.csv (do irmão), MANIFESTO.csv, ORIGEM.md
arquivo/            saídas antigas sem leitor (não muda)
tests/              test_organizacao.py, test_integridade_documentos.py + afirmacoes.csv,
                    test_copias_irmao.py + hashes_ast_origem.csv, test_cadernos.py
logs/etapas/        marcas <etapa>.ok do Snakefile (não versionado)
```

### 4b. Regras da organização (as mesmas do irmão; `tests/test_organizacao.py` confere)

- **Script = orquestração.** Nenhum script importa outro: sem `load_step`, sem
  `spec_from_file_location`, sem `sys.path.insert`. Código usado por mais de uma etapa fica em
  `src/derretimento_basal/`.
- **Nome = verbo no infinitivo + objeto**, sem número. A ordem está no `Snakefile`.
- **Tabelas e arquivos intermediários começam pelo assunto da etapa** que os grava
  (`travessia_linha_faixas.csv`, `base_espessura_segmentos.parquet`…).
- **Parâmetros em `config/<pasta>.yaml`**, uma seção por script e `compartilhados`, lidos com
  `config.parametros("<pasta>", "<script>")`. Chave repetida entre `compartilhados` e a seção é erro.
  Número com expoente no YAML precisa de ponto (`1.0e3`), senão vira texto.
- **Todo script começa com um docstring** em português: método, entradas, saídas e
  `Uso (da raiz do repositório):` seguido de `python <caminho do script>`.
- **`Snakefile`**: dicionário `ETAPAS` (script, dependências, config, argumentos); cada etapa grava
  `logs/etapas/<etapa>.ok`. `snakemake` roda a cadeia; `snakemake analises`, `snakemake figuras`
  e `snakemake tudo` o resto. Quem já tem as saídas roda antes
  `python scripts/marcar_etapas_feitas.py`.
- **Caminhos só em `src/derretimento_basal/caminhos.py`.** Nenhum outro módulo calcula a raiz.

### 4c. Fatos que condicionam qualquer mudança

- **Código do repositório irmão trazido para cá.** `nucleo_lagrangiano.py`,
  `caixa_aterramento.py`, `massa_firn_gia.py` e `massa_entrada_saida.py` foram copiados do commit
  `2cfca43483d6a5d61841684f013c42366062c9cc` do irmão, com o corpo das funções inalterado
  (`tests/hashes_ast_origem.csv`, conferido por `tests/test_copias_irmao.py`). Só mudam a linha de
  importação (`from derretimento_basal import caminhos as paths`), as constantes literais e os
  comentários; o nome curto `paths` ficou porque as constantes copiadas o usam. O hash AST depende
  da versão do Python: o CSV foi gerado com Python 3.10 e, no 3.14,
  `nucleo_lagrangiano.py:configurar` dá diferença sem que o código tenha mudado. O irmão continua
  sendo lido por **dados** (`project_dir`); as pastas de dados de lá mantêm o nome que têm lá.
- **Trocas em tempo de execução.** `forcantes.velocidade.usar_velocidade()` troca o campo de
  velocidade de `nucleo_lagrangiano` pelo de 2019–2025 (`montar_base_espessura` e
  `estimar_derretimento_por_periodo` a chamam). `avaliar_erro_hidrostatico` chama
  `nucleo.configurar("twgt")`. Não mude o corpo de `nucleo_lagrangiano` para evitar isso: as
  funções copiadas leem os globais do próprio módulo.
- **Dados grandes ficam fora do repositório** (`lingua_data`, `project_dir`, `workspace_dir`, em
  `config/caminhos.yaml`; um `config/paths.yaml` antigo ainda é lido). Nada aqui roda sem essas
  pastas. Os arquivos intermediários de `lingua_data` seguem os nomes do código; numa máquina com
  dados de nome antigo, rode `scripts/renomear_dados_intermediarios.py`.
- **Dados de figura sem gravador.** `outputs/figures/dados/lingua_gl2019.csv`,
  `lingua_coerente_2019.csv` e `lingua_fracao_coerente.csv` vêm de uma sessão interativa
  (`recursos/MANIFESTO.csv`). As execuções de `estimar_derretimento_lingua.py` com
  `--periodo`/`--rotulo` que `exportar_tabelas_derivadas.py` lê também não estão no `Snakefile`.
  Nenhum arquivo de `outputs/` é apagado ou regenerado sem pedido.
- **`thwaites-melange-crevasses` lê saídas daqui** (máscara coerente, base ATL06 e base de
  espessura em `lingua_data`). Mudou o nome de um desses arquivos, ele precisa ser atualizado lá.

## 5. Trabalho com vários agentes (Orca)

- **Uma tarefa = um branch = um pull request.** A tarefa tem identificador, escopo fechado e lista
  dos arquivos que pode tocar.
- **Dois agentes nunca editam os mesmos arquivos ao mesmo tempo.** Em paralelo, só tarefas com
  arquivos disjuntos, como pastas diferentes ou repositórios diferentes.
- **Quem escreve não revisa.** O PR de um modelo é revisado pelo outro; a divergência entre eles
  fica registrada no PR e, se for científica, vai para o autor como pergunta (regra 3.4).
- **Nenhum agente faz merge nem push para `main`.** O merge é sempre do autor.
- **Agente que só lê não escreve.** Tarefas de inventário e revisão não alteram arquivos; o
  resultado delas é um relatório.
- **Ficou fora do escopo, vira nota no PR**, não mudança escondida no mesmo commit.

## 6. Quando uma tarefa está pronta

- [ ] `pytest` passa. Cada xfail leva o código da divergência (DIV-xx) que o explica.
- [ ] Nenhum arquivo de `outputs/tables/` mudou, ou cada mudança está explicada no PR com a
      causa.
- [ ] Se tocou LaTeX (`docs/relatorio/relatorio.tex`): compila sem referência ou citação indefinida e sem
      linha passando da margem. O arquivo usa `pdflatex` (`\documentclass{article}` com
      `inputenc`); confirme o motor antes de compilar.
- [ ] Mudança de método registrada em `docs/ESCOLHAS.md`, com o porquê e a evidência.
- [ ] A descrição do PR diz:
  - o que mudou;
  - por quê;
  - a classificação (a/b/c);
  - como foi conferido;
  - o que ficou em aberto.

## 7. Comandos

Todos a partir da raiz do repositório.

```
conda env create -f environment.yml          # cria o ambiente (instala o pacote com pip install -e .)
cp config/caminhos.example.yaml config/caminhos.yaml   # depois edite as três pastas
PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider   # organização, integridade número × tabela, cópias do irmão, cadernos
python scripts/marcar_etapas_feitas.py       # só se as saídas já existem e não se quer refazer tudo
snakemake -c1                                # cadeia principal
snakemake -c1 analises                       # verificação independente (curva m(d) e caixa de fluxo)
snakemake -c1 figuras                        # dados das figuras, figuras do artigo (R) e do relatório
python scripts/<pasta>/<etapa>.py            # uma etapa só (comando exato no cabeçalho)
git diff --stat outputs/tables               # depois de rodar: deve sair vazio
```

`dividir_caixa_fluxo.py` roda com `CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50` (o `Snakefile` define).
Rodar qualquer etapa exige as pastas de dados do `config/caminhos.yaml` e o repositório irmão em
`project_dir`; `pytest`, `desenhar_figuras_relatorio.py` e a leitura dos CSVs não exigem.
