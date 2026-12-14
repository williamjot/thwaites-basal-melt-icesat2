# Derretimento basal da Geleira Thwaites com o ICESat-2

Este site reúne os cadernos didáticos do repositório
[thwaites-basal-melt-icesat2](https://github.com/williamjot/thwaites-basal-melt-icesat2): código e
tabelas de uma estimativa, com o ICESat-2, do derretimento na base do gelo flutuante perto da linha
de aterramento da Geleira Thwaites, Antártica Ocidental, de 2019 a 2026. A estimativa cobre o tronco
principal e a Thwaites Eastern Ice Shelf (TEIS) até 20 km a jusante da linha de aterramento, sobre
gelo ainda coerente (isto é, que não é mélange).

## Visão geral do método

O derretimento é calculado em referencial lagrangiano. A borda livre do ATL06 do ICESat-2 é
convertida em espessura hidrostática; parcelas de gelo são advectadas com a velocidade do ITS_LIVE;
e a variação de espessura ao longo de cada parcela é combinada com a divergência do fluxo e o balanço
de massa superficial:

$$
m = \frac{\mathrm{SMB}}{\rho_i} - \frac{DH}{Dt} - H\,\nabla\!\cdot\!\mathbf{v}
$$

Uma caixa de fluxo euleriana no tronco (etapa L13) serve de controle independente.

Cada teste foi escrito no pré-registro (`docs/preregistration.md`) antes de ser rodado, e os testes
que falharam são relatados como falhados.

## Como ler os resultados

Os valores numéricos **não são reproduzidos neste site**: eles vivem nas tabelas versionadas em
`results/tables/` e no
[README do repositório](https://github.com/williamjot/thwaites-basal-melt-icesat2#results-in-brief).
Os cadernos mostram o método com dados sintéticos e terminam lendo essas tabelas reais.

## Limitações conhecidas

- **Zona de flexão.** A espessura hidrostática não vale perto da linha de aterramento; as faixas mais
  próximas dependem de uma correção (L03b) calibrada com radar.
- **Último período.** Os valores de 2024 em diante são condicionais: a velocidade vem só do ITS_LIVE,
  o conteúdo de ar do firn é mantido constante após 2025, e janelas mais curtas mudam o valor do tronco.
- **Faixa 0–1 km do tronco.** Oscila entre períodos e fica na zona de flexão; não é interpretada.
- **Advecção.** Uma velocidade errada desloca as parcelas e enviesa o ajuste da variação de espessura.
- **Dados das figuras.** Alguns CSV de `results/figure_data/` vêm de uma sessão interativa anterior,
  sem script que os gere.

A lista completa e atualizada está em "Known limitations" no README do repositório.

## Dados

Nenhum dado de entrada é guardado no repositório. Os grânulos do ICESat-2 são baixados um a um, as
variáveis necessárias são extraídas e o arquivo `.h5` é apagado. **Por isso os cadernos não são
reexecutados neste site**: as saídas exibidas são as já gravadas nos arquivos `.ipynb`.

## Conteúdo

::::{grid} 1 2 2 2
:gutter: 3

:::{grid-item-card} Cadernos 00–07
:link: cadernos
:link-type: doc
Física, matemática e estatística do derretimento basal, com dados sintéticos e tabelas reais.
:::

:::{grid-item-card} Trilha de estudo
:link: estudo
:link-type: doc
Exercícios de física, matemática e estatística, com conferência automática.
:::

:::{grid-item-card} Soluções
:link: solucoes
:link-type: doc
Os mesmos cadernos de estudo, com os exercícios resolvidos.
:::

:::{grid-item-card} Mapa das etapas
:link: mapa_etapas
:link-type: doc
Correspondência entre os identificadores L02…L13, os scripts, as entradas e as saídas.
:::
::::

```{toctree}
:maxdepth: 2
:caption: Cadernos

cadernos
```

```{toctree}
:maxdepth: 2
:caption: Trilha de estudo

estudo
```

```{toctree}
:maxdepth: 2
:caption: Soluções dos exercícios

solucoes
```

```{toctree}
:maxdepth: 1
:caption: Referência

mapa_etapas
```
