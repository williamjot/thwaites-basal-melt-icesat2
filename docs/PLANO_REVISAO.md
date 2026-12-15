# Plano de revisão para o TCC (dezembro de 2026)

> **Caminhos antigos.** Este documento é anterior à reorganização de 2026-12-15 (D56) e cita os
> caminhos da época: `workflow/` (hoje `scripts/` e `analises/`), `results/` (`outputs/`),
> `Report/` (`docs/relatorio/`), `figures/` (`figuras/`), `docs/decisions.md` (`docs/DECISOES.md`) e
> `docs/preregistration.md` (`docs/PRE_REGISTRO.md`). A correspondência de cada script está em
> `docs/MAPA_ETAPAS.md`. O texto abaixo não foi alterado.

Objetivo: deixar este repositório (`thwaites-basal-melt-icesat2`) revisado, documentado e
explicável a uma banca. Ao fim, cada número do texto tem tabela de origem, cada script tem papel
claro, a interface com o repositório irmão `thwaites-dynamic-thinning` está descrita e cada
escolha de método tem justificativa registrada.

Adaptado do `docs/PLANO_REVISAO.md` do irmão. As regras de trabalho estão em
[`AGENTS.md`](../AGENTS.md). Este documento diz **o que** fazer e **em que ordem**. Cada tarefa
tem um cartão que pode ser entregue a um agente do Orca do jeito que está.

## Papéis

| Papel | Quem | Faz |
|---|---|---|
| Autor | William | decide método, escopo e o que entra no texto; faz todo merge |
| Coordenador | Claude Opus | reparte as tarefas, revisa cada diff e cada relatório, leva as decisões ao autor |
| Executor mecânico | Claude `sonnet-5-5` | tarefas sem decisão científica: mapas, órfãos, referências, renomeações |
| Executor científico | Claude `opus-5-5` | tarefas que pesam método, risco e divergência |
| Revisor | quem **não** executou; nas tarefas científicas, também um Gemini real (agente antigravity) | revisa contra o cartão e o `AGENTS.md`, refazendo buscas e contas |

Regra: quem escreve não revisa. O coordenador revisa todas as entregas. Nas tarefas científicas
(I2c, I4b), um Gemini real revisa de forma independente, e a divergência entre os revisores vai
para o autor.

## Fases

```
Fase 0  este AGENTS.md (CLAUDE.md e GEMINI.md apontam para ele)
   │
Fase 1  inventário, só leitura ── I2a ─┬─ I2b ─┬─ I2c ─┬─ I4b      (em paralelo)
   │
   ▼    DECISÃO do autor sobre os relatórios
Fase 2  execução: nomes e arquitetura em português, interface com o irmão, teste de integridade,
   │             tabelas por script, README, limpeza
Fase 3  metodologia (docs/metodos) e memorandos das decisões científicas (M3)
   │
Fase 4  consolidação e revisão cruzada final ── C1
```

### Fase 0: AGENTS.md

- [x] `AGENTS.md` adaptado do irmão, com `CLAUDE.md` e `GEMINI.md` apontando para ele, e este
      plano. Estrutura atual descrita fielmente; arquitetura-alvo **proposta**, a aprovar pelo
      autor na Fase 2.
- [x] O autor revisa e aprova (ou muda) o `AGENTS.md` (aprovado em 2026-12-13).
- [x] O autor reconcilia `main` com este branch (feito em 2026-12-13).

### Fase 1: inventário (só leitura, em paralelo)

Nenhuma tarefa desta fase altera arquivo. Cada uma entrega um relatório no formato do
[modelo de relatório de inventário](#modelo-de-relatório-de-inventário). Toda afirmação traz a
prova: comando de busca e saída, `arquivo:linha` ou valor lido do CSV.

| Id | Modelo | O que levantar | Revisão |
|---|---|---|---|
| I2a | `sonnet-5-5` | mapa dado → script → tabela → figura → texto; órfãos (tabelas, figuras, scripts, cadernos e documentos que nada usa), cada um com a busca que o prova | coordenador |
| I2b | `opus-5-5` | interface com `thwaites-dynamic-thinning` (o que `project_dir` fornece, o que `load_external` carrega: `40_meng_replica` e `28b_caixa_aterramento`; o que o irmão lê daqui) e reprodutibilidade (o que roda do zero, o que depende de arquivo fora do git, como as `results/figure_data/lingua_*.csv`) | coordenador |
| I2c | `opus-5-5` | divergências texto × tabela (README, `Report/relatorio.tex`, `docs/metodos/metodos.md`, cadernos) e riscos científicos: o que não se sustentaria numa banca, com o risco concreto | coordenador e Gemini real |
| I4b | `sonnet-5-5` | referências do relatório e da metodologia conferidas por DOI (autores, ano, revista, volume, páginas); listar divergências sem corrigir | coordenador e Gemini real |

### Decisão do autor

O coordenador junta I2a–I4b numa lista de propostas, cada uma classificada como (a) análise
sobre o que existe, (b) reprocessamento ou (c) dado novo. O autor aprova, recusa ou adia cada
item. Só os itens aprovados viram tarefas da Fase 2. A lista das decisões científicas abertas
(regra 3.4 do `AGENTS.md`) também sai daqui.

### Fase 2: execução neste repositório

As tarefas exatas saem da Fase 1 e da decisão do autor. Os temas já previstos:

- nomes e arquitetura em português (seção 4b do `AGENTS.md`): nome do pacote, pastas, nomes dos
  scripts, `config/<pasta>.yaml`, `Snakefile`, `docs/DECISOES.md`, `docs/MAPA_ETAPAS.md`,
  com os identificadores L02…L13 preservados;
- interface com o irmão: o que `project_dir` e `load_external` exigem, documentado e testado;
- teste de integridade com `tests/afirmacoes.csv` (hoje não existe; ver regra 3.2);
- tabelas por script: cada número do texto com tabela de origem, inclusive os que hoje vêm de
  `results/figure_data/lingua_*.csv`, que nenhum script gera;
- README; limpeza dos órfãos aprovados.

Renomear scripts (classe b se mexer em código; a se só mover) exige que `results/tables/` fique
idêntico: o critério de aceite é a comparação byte a byte das tabelas antes e depois, ou a
explicação de cada diferença.

### Fase 3: metodologia e decisões científicas

| Id | Tarefa | Classe |
|---|---|---|
| M1 | Atualizar `docs/metodos` (hoje `docs/metodos/metodos.md`, rascunho de 2026-12-11) à estrutura nova e conferir seus números contra as tabelas | (a) |
| M3 | Um memorando por decisão científica aberta (a lista sai da Fase 1), com opções, efeito de cada uma e tabela de apoio. **O agente não decide: o autor decide.** | (a) |

### Fase 4: consolidação

| Id | Tarefa |
|---|---|
| C1 | Revisão cruzada do conjunto por quem menos executou. Entrega um relatório: o que mudou, por quê, como foi conferido e o que ficou em aberto. É o documento para mostrar à banca. |

## Modelo de cartão de tarefa

Cole isto como pedido para o agente executor no Orca, preenchido:

```
Tarefa <Id>: <título>
Repositório e branch base: <repo>, <branch>
Leia AGENTS.md antes de começar.
Objetivo: <uma ou duas frases>
Arquivos que pode alterar: <lista>. Não altere nenhum outro.
Classe: (a) | (b) | (c)
Critério de aceite: <ex.: pytest passa; results/tables idêntico>
Entrega: um PR com o que mudou, por quê, como foi conferido e o que ficou em aberto.
Se precisar de decisão de método ou de escopo: pare e pergunte, não decida.
```

## Modelo de relatório de inventário

```
Inventário <Id> — <repositório> — <data>
1. Visão geral: o que o repositório faz, em 5 linhas.
2. Mapa: dado → script → tabela → figura → texto (tabela).
3. Órfãos: arquivos que nada usa, cada um com a prova (busca feita).
4. Divergências: texto × tabela × código, cada uma com local e valores.
5. Riscos científicos: o que não se sustentaria numa revisão, com o risco concreto.
6. Propostas: cada uma com classe (a/b/c), arquivos afetados e esforço.
Nada foi alterado.
```
