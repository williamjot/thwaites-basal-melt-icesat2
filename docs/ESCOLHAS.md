# Escolhas do método

Cada escolha do método, com o porquê e a evidência que a sustenta. O método completo está em
`docs/metodos/metodos.md`; os números vêm das tabelas de `outputs/tables/`.

## 1. Onde o derretimento é medido: só no gelo coerente

A máscara herdada do MEaSUREs para a língua (rapidez ≥ 1.000 m/a, 2.081 km²) é, em 2019–2023,
quase toda mar com mélange: bordo livre mediano de 2,5 m e espessura média negativa em 86 % das
células. Um derretimento calculado nela não tem significado. Por isso o método só usa **gelo coerente**,
definido por ciclo do ICESat-2: bordo livre ≥ 15 m em ≥ 3 km contínuos ao longo da trilha
(`mascarar_gelo_coerente.py`).

Evidência: a máscara concorda com as frentes do IceLines em 16 de 21 ciclos (3 não testáveis) e é
robusta aos limiares. Onde não há frente, a origem usa a frente do IceLines: a origem sem frente
reprova (70,6 % de concordância com a IceLines).

## 2. Espessura hidrostática e a correção perto da linha

A espessura vem do bordo livre por equilíbrio hidrostático. Contra o radar MCoRDS 2009–2018, a
correção da hidrostática só se valida em 0–5 km da linha (2 voos), e radar e hidrostática discordam
em ±150 m entre voos. Por isso:

- a correção é aplicada só em 0–5 km;
- todo resultado perto da linha é dado **com e sem correção**;
- abaixo de 3 km o gelo ainda flexiona com a maré, e a hidrostática é suposição. O único teste é a
  concordância com e sem correção, que se mantém.

## 3. Método lagrangiano e de onde partem as parcelas

O derretimento é m = SMB/ρi − DH/Dt − H∇·v, com DH/Dt medido seguindo a parcela de gelo e H∇·v
pela divergência do fluxo (`nucleo_lagrangiano.py`, `derretimento/lagrangiano.py`). Em cada célula
de origem, a altura é ajustada por um plano no espaço com tendência linear no tempo.

- **Parcelas que cruzam a linha.** Aceitar como origem o gelo apoiado até 10 km a montante da linha
  dá o primeiro quilômetro depois dela (47 % das parcelas estavam apoiadas na origem). Sem isso, a
  faixa 0–5 km seria, na prática, 3–5 km.
- **Origem no início de cada período.** Para comparar períodos, cada parcela parte da posição do
  início do período, não de uma data fixa.

## 4. Resultado por faixa de distância, não por mapa

O mapa célula a célula não se sustenta: a consistência entre metades de RGT é baixa (r = 0,37 na
língua; r = 0,34 no mapa de 1 km da TEIS). Células menores que 1 km deixam buracos entre as trilhas
advectadas (27 % da máscara sem dado com 500 m, 52 % com 250 m), e a resolução transversal fica
limitada a ~1–2 km pelo espaçamento das trilhas. A média não depende da resolução (6,5–7,0 m/a na
TEIS). Por isso o resultado é dado **por faixa de distância à linha**, e o mapa de 1 km só ilustra.

## 5. Linha de aterramento composta por ano

A linha InSAR de alguns anos cobre pouco da caixa (2022: 55 km; 2024: 119 km). Usada crua, ela
errava a distância à linha em 38–72 km na TEIS em 2022–24 e classificava como flutuante 12 % dos
segmentos de 2023 que eram gelo apoiado. Por isso a distância usa uma **linha composta por ano**:
a linha do ano onde ela existe, a do ano mais próximo onde falta. O critério de consistência passa
no tronco e reprova por pouco na TEIS 2023–25 (2–3 % das células).

## 6. Dados e forçantes

- Base de espessura até 2026,72; velocidade ITS_LIVE 2019–2025; firn e SMB do IMAU-FDM emendado
  com a anomalia do GEMB até 2025,96.
- Mantidos: quality = 0 do ATL06 e os critérios de aceitação do ajuste por célula (janela de 2 km,
  n ≥ 30, se(a6) ≤ 0,5).
- Firn e SMB por inverso da distância só a partir de nós válidos: os nós sem dado do modelo de firn
  de 27 km na costa cobriam 25 % da área e distorciam a média.
- **Sensibilidade ao firn.** Na série anual da TEIS, 54 % da variância vem do termo de firn do
  modelo e 39 % da altimetria. Um pico isolado da série não pode ser atribuído ao oceano sem testar
  outro modelo de firn.

## 7. Mudança no tempo: o que conta como detectada

Uma mudança entre períodos só é relatada se passa de 2σ e o sinal não muda com a correção de
espessura nem com o campo de velocidade. O que não passa é relatado como **não detectável, com o
limite** (a menor diferença que seria detectada), nunca como "constante".

- Detectadas: tronco a 8–20 km, p3 − p2 = −32 ± 10 m/a; TEIS 0–20 km, p2 − p1 = −6 ± 2 m/a.
- Tronco 0–5 km: nada detectado; limite 2σ de 19–47 m/a.
- A faixa 0–1 km do tronco passa no critério mas não é interpretada (zona de flexão, faixa isolada).
- p3 é condicional à FAC mantida depois de 2025,96 e à velocidade de 2025 só do ITS_LIVE.

## 8. Verificação independente pela caixa euleriana

A caixa fixa do tronco mede o derretimento pelo balanço de fluxos (`dividir_caixa_fluxo.py`):
entra pela porta de terra, sai pela de mar, e o derretimento fecha a conta com a variação de massa
medida pelo ICESat-2. Os dois métodos compartilham só o ICESat-2 e a hidrostática.

- **Área de conversão.** M_b em Gt/a vira m/a dividido pela área flutuante de cada ano pela linha
  composta (571–665 km², média 604), e não pela área da união rasterizada das linhas (380 km²), que
  deixa de fora 404 km² com distância exatamente 0 e inflava o resultado por um fator 1,59.
- **A parte apoiada fecha.** A sub-caixa de −10 a −3 km dá 0,7 ± 4,0 Gt/a: a porta de terra, a
  espessura do BedMachine, a velocidade e o dM/dt não criam desequilíbrio.
- **Resultado.** Tronco 0–5 km: 86 ± 10 m/a com a porta de mar medida pelo ICESat-2 e 64 ± 10 com
  a do BedMachine, contra 74 ± 7 e 84 ± 8 do lagrangiano. A caixa confirma a ordem de grandeza; a
  escolha da espessura na porta de mar abre 22 m/a, mais que o σ do lagrangiano.
- Os totais em Gt/a do projeto irmão valem, mas a distância R_M = 5 km no tronco conta a partir da
  borda externa da faixa de linhas, não da linha do ano.

## 9. Código, cadernos e publicação

- **Código vindo do irmão.** `nucleo_lagrangiano.py`, `caixa_aterramento.py`, `massa_firn_gia.py`
  e `massa_entrada_saida.py` são cópias do `thwaites-dynamic-thinning` (commit `2cfca434`) com o
  corpo das funções inalterado, conferido por hash AST (`tests/test_copias_irmao.py`). As funções
  copiadas leem os globais do próprio módulo, então a troca do campo de velocidade é feita em tempo
  de execução (`forcantes.velocidade.usar_velocidade`), sem mudar o corpo.
- **Cadernos.** Cada caderno ensina com dados sintéticos e termina nas tabelas de
  `outputs/tables/`. `tests/test_cadernos.py` executa todos contra as tabelas, porque o portal
  mostra as saídas gravadas e não executa nada.
- **Publicação.** Os cadernos e o código são publicados na seção "Derretimento basal" do portal
  `thwaites-notebooks`, que lê este repositório a cada build e não guarda cópia. O endereço antigo
  do site deste repositório redireciona para o portal (`docs/redirecionar_site.py`).

## 10. Em aberto

- A conferência 1 da base de espessura reprova (`base_espessura_consistencia.csv`,
  `consistencia_passa = False`: 13,5 % das passagens com diferença de contagem ≤ 2 %, contra 95 %
  exigidos). Caderno 08.
- O σ de 0–5 km em `travessia_linha_0a5km.csv` soma em quadratura os σ das faixas (supõe faixas
  independentes) e, na TEIS, pula a faixa 2–3 km, cujo σ é NaN porque as 7 células vêm de um só
  grupo de trilhas. O σ da TEIS sai subestimado. Caderno 09. Decisão do autor.
- `SIS_K` da caixa (`config/caixa_fluxo.yaml`) depende de uma decisão aberta no irmão.
