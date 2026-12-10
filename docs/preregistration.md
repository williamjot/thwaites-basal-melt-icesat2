# Plano da língua — critérios escritos ANTES (2026-12-07)

> Extracted on 2026-12-10 from the joint pre-registration log of the Thwaites tongue
> project (now `thwaites-melange-crevasses/docs/preregistration.md`). Only the sections of
> the basal-melt steps (L2, L3, L3b, L4–L5, L5c, L6a, L8, L9, L10, L11, L13) and the shared
> phase headers are kept. Section text is unchanged; file names in it are the former ones
> (`docs/script_index.csv` maps them to the current paths).

## L1 — Inventário de dados (feito em 2026-12-07)

| dado | onde | serve para |
|---|---|---|
| ATL06 r007 2019–2023 na língua, maré e DAC tirados (6,8 M segmentos, 34 RGT) | `../data/interim/meng_twgt/pontos.parquet` | L2, L4, L5 |
| ATL06 r007 da plataforma toda, 2018–2024 | `../data/atl06_plataforma` | estender a 2024 |
| Radar IceBridge MCoRDS L2, 84 voos 2009–2018 | `../../data/validation/mcords` | L3 |
| Linhas de aterramento InSAR datadas 1992–2025 | `../../data/grounding/processed/InSAR_GL_ASE_v02.1.gpkg` | distância à linha (L3, L5) |
| Frentes IceLines Thwaites1/2, 2015–2024 (548 linhas) | `../../data/calving_fronts.parquet` | conferir L2 |
| Velocidade ITS_LIVE anual | `../../data/velocity_itslive_annual.nc` | L5 |
| Firn IMAU, SMB RACMO/GEMB | como na réplica de Meng | L4, L5 |
| ApRES ITGC na TEIS 2020–21 | `../../data/validation/apres_teis` | não cobre a língua |

**Radar depois de 2018.** Na busca de 2026-12-07 não achei espessura por radar sobre a língua em
2019–2025:
- o levantamento aéreo BAS 2019/20 (PDC 01520) fica 70–180 km a montante;
- o radar terrestre USAP-DC 601860 (2019/20) é do acampamento na zona de aterramento, para
  segurança, e precisa ser conferido antes de baixar.

Por isso L3 usa o MCoRDS de 2009–2018 para medir o erro da hidrostática, e não para dar a espessura
de 2019–2023.

## L2 — Máscara de gelo coerente por data

**Ideia.** A plataforma é contínua por quilômetros. O mélange é feito de blocos menores que isso,
com água e gelo marinho entre eles. Ao longo de cada trilha, um trecho é "gelo coerente" quando o
bordo livre fica alto e sem interrupção por uma distância longa.

**Regras (por passagem: RGT × ciclo × feixe):**
- bordo livre fb = h − geoide − (−1,65 m), com h já sem maré e DAC;
- segmento espesso: fb ≥ **F = 15 m** (H ≈ 140 m; o gelo marinho fica < 2 m, a língua > 30 m);
- trecho coerente: sequência de segmentos espessos com buracos ≤ **300 m** e comprimento ≥
  **L = 3 km**;
- ponto coerente: pertence a um trecho coerente;
- célula de 1 km numa época (ciclo de 91 dias): coerente se ≥ 20 segmentos e ≥ 80 % deles são
  coerentes; "mélange/água" se < 20 %; mista no meio; sem dado se < 20 segmentos.

**Sensibilidade a declarar:** F = 10 e 20 m; L = 2 e 5 km.

**Conferência independente (não calibra nada).** A frente IceLines mais próxima de cada época deve
ficar na borda da área coerente:
- ≥ 80 % das células coerentes a montante da frente da época;
- ≤ 20 % das células a jusante classificadas como coerentes.
Se falhar, digo onde e por quê, antes de seguir para L5.

**Limitação conhecida.** Um iceberg grande e inteiro (> 3 km) passa por coerente. Isso se resolve em
L5: a trajetória da parcela tem de começar ligada à linha de aterramento.

## L3 — Erro da hidrostática com MCoRDS 2009–2018

**Medida.** Em cada voo, compara-se a espessura medida pelo radar com a hidrostática calculada da
superfície do próprio voo: H_hidro = K·(s − geoide − MDT − h_firn). A diferença é dH = H_hidro − H_radar,
em função da distância à linha InSAR do mesmo ano (ou do ano mais próximo).

**Critério escrito antes:**
- ajusta-se o perfil dH(d) com voos ≤ 2014 e valida-se com voos 2016–2018;
- a correção vale se reduzir o erro absoluto mediano na validação em ≥ 30 % na faixa 0–5 km;
- fora da faixa em que passar, a hidrostática fica sem correção, e a faixa sem correção é
  excluída de L5;
- a unidade independente é o voo.

**Atenção.** O firn usado será o mesmo de L4. O MDT de −1,65 m é medido no oceano aberto (D27).

## L4–L6 (critérios detalhados antes de cada etapa)

- **L4.** H(t) = K·(fb − h_firn) com a correção de L3 em função da distância à linha da data.
- **L5.** Derretimento lagrangiano: m = SMB/ρi − DH/Dt − H∇·v. Entram só parcelas cuja trajetória
  inteira (2019 → observação) fica em células coerentes e começa a ≤ 10 km da linha. Ruído por
  metades RGT, como na TEIS.
- **L6.** Consistência entre RGT, comparação com estimativas publicadas da língua (por exemplo,
  Adusumilli et al. 2020 e NSIDC-0792 até 2017) e com o modelo de Davis/Schmidt 2023 (~50 m/a
  previsto na língua).

## Resultado L2 (2026-12-07; critério acima inalterado)

`pipeline/L2_mascara_coerente.py`; `data/interim/L2_celulas.parquet`;
`outputs/tables/L2_conferencia.csv`, `L2_resumo.csv`.

| configuração (F, L) | ciclos | % coerentes a montante (mediana) | % jusante coerente (mediana) | ciclos que passam | área coerente a montante (km², mediana) |
|---|---|---|---|---|---|
| **15 m, 3 km** (principal) | 21 | 100 | 0 | 16 | 448 |
| 10 m, 3 km | 21 | 100 | 0 | 16 | 487 |
| 20 m, 3 km | 21 | 100 | 0 | 16 | 439 |
| 15 m, 2 km | 21 | 100 | 0 | 14 | 483 |
| 15 m, 5 km | 21 | 100 | 0 | 16 | 413 |

**A máscara concorda com as frentes do IceLines, e é robusta aos limiares.**
- Dos 5 ciclos que não passam, 3 não têm células a jusante da frente (10, 15, 16). Não dá para
  testar, mas não é falha.
- **Ciclo 4 (2019,64) falha:** 49 células de gelo grosso (bordo livre 46 m, 4,4 km/a) ficam a
  jusante da frente IceLines de 2019,625. Ou é a ponta da língua já solta, ou a frente está mal
  traçada. É o caso "bloco grande" previsto como limitação. Em L5, a regra "trajetória ligada à
  linha" deve excluí-lo.
- **Ciclo 17 (2022,85) falha por pouco:** 7 de 27 células a jusante (amostra pequena; gelo lento,
  junto à TEIS).

**Área.** Da área coerente a montante (mediana 448 km² por ciclo):
- 157 km² são TEIS (a caixa pega a parte sul dela);
- **274 km² são a língua (v ≥ 1.000 m/a)**;
- 30 km² são outro gelo lento.
É esse pedaço de língua que pode receber o derretimento.

**O que se vê.** ~~A língua coerente encolhe de 2019 a 2023~~ (corrigido em 2026-12-07, ver L5).
Essa frase vinha só da comparação visual de mapas de ciclos diferentes, cada um com trilhas
diferentes. A fração das células observadas da língua que é coerente fica em 20–32 % em todos os
ciclos de 2019 a 2023, sem tendência.

## Resultado L3 (v1, 2026-12-07; critério inalterado)

`pipeline/L3_erro_hidrostatico.py`; `outputs/tables/L3_curva.csv`, `L3_validacao.csv`.

**Bug corrigido antes do resultado.** No MCoRDS IRMCR2, `SURFACE` e `BOTTOM` são distâncias a
partir do avião (BOTTOM − SURFACE = THICK). A altitude da superfície é ELEVATION − SURFACE. A
primeira rodada usou SURFACE como altitude e deu dH ≈ 3.500 m.

| faixa | voos (validação) | erro sem correção | com correção | redução | passa |
|---|---|---|---|---|---|
| 0–5 km | 3 | 194 m | 114 m | 41 % | sim |
| 5–10 km | 3 | 68 m | 133 m | −96 % | não |
| 10–20 km | 2 | 164 m | 166 m | −1 % | não |
| 20–30 km | 1 | 113 m | 193 m | −72 % | não |

**Diagnóstico.** O dH mediano por voo a 3–20 km varia de −490 a +470 m. Os voos ruins passam por:
- mélange (bordo livre ~19 m sobre radar de ~500 m);
- gelo apoiado ou ilhas de ancoragem (bordo livre ~200 m);
- linhas de aterramento de anos diferentes.
Os voos sobre plataforma limpa (H_hidro/H_radar = 0,87–1,06) têm dH de −65 a +27 m. A curva v1
mistura esses casos e não serve.

## L3b — mesmo teste só com gelo coerente (critério escrito ANTES de rodar)

- **Filtro de coerência no radar**, igual ao L2 e aplicado à superfície do próprio voo: fb ≥ 15 m
  e trecho contínuo ≥ 3 km com buracos ≤ 300 m.
- **Domínio:** os pontos ficam dentro do polígono flutuante do MEaSUREs v2 (2007–09). Ficam fora os
  pontos a < 2 km de qualquer linha InSAR que não seja a linha principal (ilhas de ancoragem).
- Mesma calibração (≤ 2014) e validação (2016–2018), mesmo critério (redução ≥ 30 % por faixa),
  e o voo continua a ser a unidade.
- A seleção não usa H_radar nem a razão H_hidro/H_radar (seria circular).

## Resultado L3b (2026-12-07; critério inalterado)

`pipeline/L3b_erro_hidrostatico_coerente.py`; `outputs/tables/L3b_curva.csv`, `L3b_validacao.csv`.

**Correção de geometria feita antes do resultado.** Em 2016–17 a linha InSAR vem em 707–1.239
pedaços. A regra "maior pedaço" escolhia um trecho errado (distâncias de 120 km). Passou a ser
"todos os pedaços, menos anéis fechados < 50 km", que são as ilhas de ancoragem.

| faixa | voos calibração | dH calibração (mediana) | DP entre voos | voos validação | erro sem → com correção | redução | passa |
|---|---|---|---|---|---|---|---|
| 0–5 km | 10 | −90 m | 142 m | 2 | 163 → 69 m | 57 % | sim |
| 5–10 km | 8 | −64 m | 130 m | 3 | 35 → 110 m | −214 % | não |
| 10–20 km | 6 | −36 m | 197 m | 0 | — | — | não testável |
| 20–30 km | 1 | −132 m | — | 0 | — | — | não testável |

**Leitura:**
1. **O que domina é a dispersão entre voos, não uma curva com a distância.** Mesmo só com gelo
   coerente e flutuante, o DP de dH entre voos é 130–200 m, ~30 % de H (~500 m). Três voos
   (2010-11-19, 2012-10-12, 2012-10-23) têm H_hidro/H_radar de 0,3–0,7.
2. **A correção passa só em 0–5 km, e com 2 voos de validação.** É fraca. Em 5–10 km ela piora o
   erro. Depois de 10 km não há validação.
3. **A hidrostática na língua tem incerteza estrutural de ~±150 m (~30 %)** contra o radar, a
   qualquer distância. Não se sabe se o erro está no radar (fundo difícil de traçar sob gelo fendido)
   ou na hidrostática (firn, densidade, ponte elástica de blocos). Os dados não separam os dois.
4. **Ambiguidade na regra de L3.** O texto diz que "a faixa sem correção é excluída de L5". Lido ao
   pé da letra, só 0–5 km entraria em L5. A intenção era excluir só as faixas perto da linha que
   falhassem. Fica para decisão do usuário, sem reinterpretar por conta própria.

## Decisão do usuário sobre L3 (2026-12-07)

"Sim, seguir" com a regra proposta:
- correção de espessura em 0–5 km pela curva de calibração do L3b;
- hidrostática sem correção além de 5 km;
- ±150 m de incerteza estrutural de H levados até o derretimento.

## L4–L5 — critérios escritos ANTES (2026-12-07)

**L4 — espessura por segmento ATL06 (2019–2023):**
- h_eq = fb − FAC(t) − corr(d)/K. Com isso, H = K·h_eq.
- fb = h − geoide + 1,65 (h sem maré e DAC); FAC do IMAU interpolado no tempo do segmento.
- d = distância com sinal à linha InSAR do mesmo ano (há linhas em todos os anos de 2019 a 2023),
  sem anéis de ilha.
- corr(d) = curva do L3b (mediana por faixa de 1 km, calibração ≤ 2014), interpolada em
  0 ≤ d ≤ 5 km; zero fora.
- Só entram segmentos coerentes no próprio tempo: regra do L2, F = 15 m, L = 3 km.

**L5 — derretimento lagrangiano:**
- **Posição em 2019.** Cada segmento é levado de volta a 2019-01-01 (RK2, ITS_LIVE 2019–2022; cache
  `../data/interim/meng_twgt/pontos_x19.parquet`).
- **Parcela válida.** Coerente no próprio tempo, e com a posição de 2019 numa célula de 1 km
  coerente e a montante da frente em algum dos ciclos 2–3 (início de 2019).
- **Ajuste.** Grade de 1 km com janela de 2 km nas posições de 2019. É o ajuste de plano de Meng
  (polinômio de 2º grau mais tendência, corte de 15 m e 3σ, n ≥ 30, ≥ 2 anos, EP ≤ 0,5 m/a) sobre
  h_eq. Daí DH/Dt = K·a6.
- **Divergência — diferença declarada em relação a Meng.** O termo H∇·v é a média, entre os
  segmentos da célula, de H_i·∇·v̄(x_i, y_i) na posição real de cada segmento, e não na posição de
  2019. Com deslocamentos de 4–15 km, a posição de 2019 enviesaria o termo. ∇·v̄ vem de plano 3×3
  numa grade de 1 km (ITS_LIVE 2019–2022).
- **Balanço.** m = SMB/ρi − DH/Dt − ⟨H∇·v⟩.

**Incerteza por célula:**
- estatística: K·EP(a6);
- estrutural de H: 150 m·|⟨∇·v⟩|;
- ruído pelo teste de metades por RGT (par × ímpar), como na TEIS.

**O que será reportado e como ler:**
1. Média e mediana na área válida, por faixa de distância (posição média do segmento): 0–5, 5–10,
   10–20 km.
2. O mapa vale célula a célula só se r(metades RGT) ≥ 0,5. Se não, só valem as médias por faixa.
3. A média de uma faixa é robusta se a diferença entre as metades RGT for menor que o σ da faixa.
   O σ da faixa usa como unidade a RGT: DP das médias por metade dividido por √2.
4. Regra de fragilidade (D37): termos −DH/Dt e −H∇·v com sinais opostos e ambos > 20 m/a.
5. Comparação, sem calibrar: ApRES/borehole MELT (2–5 m/a, na TEIS, não na língua) e o
   modelo de Davis/Schmidt 2023 (~50 m/a na língua).

**Variação no tempo (L5b, se L5 passar no item 3):** mesmo cálculo em 2019,0–2021,5 e em
2021,5–2024,0 (2,5 anos cada).

## Resultado L4–L5 (2026-12-07; critérios inalterados)

`pipeline/L5_derretimento_lingua.py` (`--sem-correcao`, `--periodo`); tabelas
`outputs/tables/L5_faixas_lingua_sensibilidade.csv` e `L5b_periodos_lingua.csv`; figura
`outputs/figures/fig_L1_lingua` (`R/fig_lingua.R`).

**Amostra.** 2,68 M segmentos coerentes. Destes, 564 mil vêm de parcelas cuja origem em 2019 era
gelo coerente (23 RGT). A língua (v ≥ 1.000 m/a, fora da TEIS) tem 554 células de 1 km. A TEIS
entra como controle.

| faixa (mediana da parcela) | células | derretimento, com correção | sem correção | metades RGT (par / ímpar) | −DH/Dt | −⟨H∇·v⟩ | H mediano |
|---|---|---|---|---|---|---|---|
| < 0 km (linha de 2019 recuou) | 92 | 12 | 12 | 23 / 6 | +16 | −4 | 241 m |
| **0–5 km** | 68 | **71** (p25–p75 52–88) | 45 | 63 / 68 | +83 | −13 | 743 m |
| **5–10 km** | 106 | **49** | 33 | 39 / 63 | +74 | −27 | 579 m |
| **10–20 km** | 137 | **35** | 33 | 34 / 35 | +72 | −37 | 477 m |
| **≥ 20 km** | 151 | **18** | 18 | 23 / 23 | +30 | −13 | 285 m |
| língua toda | 554 | **34** (mediana 28) | 27 | — | +53 | −20 | 437 m |
| TEIS (controle, mesma regra) | 329 | 5,8 (mediana 3,6) | — | — | +8 | −3 | 331 m |

Leitura pelos critérios:
1. **O mapa não vale célula a célula.** Entre as metades RGT, r = 0,37 nas células da língua (< 0,5).
   Só valem as médias por faixa.
2. **Faixas além de 10 km: robustas.** As metades concordam (34/35 e 23/23) e a correção não
   mexe nelas. Mas 10–20 km cai na regra de fragilidade: −DH/Dt +72 e −H∇·v −37, sinais
   opostos e ambos > 20 m/a.
3. **0–10 km dependem da correção de espessura.** Ela soma 26 m/a em 0–5 km e 16 m/a em 5–10 km.
   - Com a correção, as metades concordam em 0–5 km (63/68). Sem ela, discordam (18/38).
   - Em 5–10 km as metades discordam nas duas versões (39/63). Essa faixa cai na regra de
     fragilidade.
   - A correção cai a zero de forma abrupta em 5 km (~100 m de H de uma vez). A regra a fixou
     assim, e o degrau pode somar afinamento artificial às parcelas que cruzam 5 km. A versão
     sem correção é o limite inferior.
   - **Faixa honesta perto da linha: 45–71 m/a em 0–5 km e 33–49 m/a em 5–10 km.**
4. **Critério 3 mal escrito.** "Diferença entre metades < σ da faixa", com σ = |diferença|/√2, é
   sempre verdadeiro. Ficou sem efeito; uso a concordância das metades acima de forma descritiva.
5. **Incerteza estrutural de H (±150 m, L3b) pesa 4–12 m/a** por faixa, via ∇·v.
6. **Controle.** A TEIS, com a mesma regra, dá 5,8 m/a: perto da réplica de Meng (7,0) e do
   ApRES/borehole MELT (2–5 m/a). A regra não infla o derretimento onde ele é baixo.
7. **Comparação.** O modelo de Davis/Schmidt 2023 prevê ~50 m/a na língua. Aqui: 45–71 m/a a
   0–5 km e 34 m/a na média da língua coerente. Não é calibração: é a primeira medida de
   satélite contra esse número.

**L5b (2019,0–2021,5 × 2021,5–2024,0): não testável.**
- Nos subperíodos quase não há células com as duas metades RGT (0–4 por faixa).
- No segundo período, a regra "origem coerente em 2019" exclui quase todo o gelo que cruzou a
  linha depois de 2019 (0–5 km: 3 células).
- Os números (2019–21: 74, 62, 34, 8 m/a; 2021–24: 59, 48, 34, 35 m/a) ficam só como descrição.
- A pergunta "muda com a desintegração" fica sem resposta. Respondê-la pede uma origem por
  período (início de cada janela), não fixa em 2019.

**Área coerente.** A fração das células observadas da língua que é coerente fica em 20–32 % por
ciclo, sem tendência em 2019–2023 (painel c). O mélange e a água ocupam 57–82 %.

## L5c — origem por período (critérios escritos em 2026-12-08, antes de rodar)

Pergunta: o derretimento basal da língua coerente mudou entre 2019,0–2021,5 e 2021,5–2024,0, quando
a língua se desintegrou? O L5b não respondeu porque fixava a origem das parcelas em 2019.

**Desenho (simétrico entre os períodos):**
- **Período p = [t0, t1).** Os segmentos coerentes do L4 com t no período são advectados para trás
  até t0. A advecção usa RK2 com a velocidade ITS_LIVE anual, igual à da réplica de Meng.
- **Origem coerente** é a célula de 1 km na posição em t0 que é "coerente" e "montante" (L2,
  F 15 m, L 3 km) nos dois ciclos mais próximos de t0:
  - p1 (t0 = 2019,0): ciclos 2–3 (t ≈ 2019,08 e 2019,37);
  - p2 (t0 = 2021,5): ciclos 11–12 (t ≈ 2021,35 e 2021,59).

  O descompasso de até 0,15 ano equivale a ~300 m a 2 km/a, abaixo da célula de 1 km. Nos dois
  períodos fica de fora o gelo que cruza a linha durante o período.
- **Grade e ajuste.** Grade de 1 km com janela de 2 km nas posições em t0. O ajuste é o de Meng
  sobre h_eq (exige ≥ 2 anos de dados na célula). DH/Dt = K·a6.
- **⟨H∇·v⟩** na posição real, com a velocidade do próprio período:
  - p1: média de 2019, 2020 e 2021;
  - p2: média de 2021 e 2022 (o ITS_LIVE aqui vai até 2022).

  Sensibilidade: campo comum 2019–2022 nos dois períodos. Assim se separa a mudança do
  derretimento da mudança do fluxo.
- **SMB** é a média do próprio período.
- **Língua** é v ≥ 1.000 m/a fora da TEIS. As faixas de distância são as mesmas da L5. A
  comparação é por faixa, não por célula, porque a célula de p1 e a de p2 seguem gelo diferente.
- **Incerteza.** A unidade independente é a trilha. Jackknife por grupos de RGT (rgt mod 5,
  G = 5): para cada período e versão, refaço o ajuste sem um grupo de cada vez e calculo a média
  de cada faixa.
  - σ_jk² = (G−1)/G · Σ(θ_g − θ̄)².
  - σ_Δ² = σ_jk,p1² + σ_jk,p2².

**Critérios:**
1. **Amostra.** Uma faixa só é comparável se tiver ≥ 15 células de língua nos dois períodos e
   todas as 5 réplicas do jackknife a definirem. Faixa abaixo disso: "não testável".
2. **Mudança detectada** em uma faixa exige três coisas:
   - Δ = m(p2) − m(p1) com |Δ| > 2·σ_Δ;
   - o mesmo sinal de Δ com e sem a correção de espessura;
   - o mesmo sinal com a divergência por período e com o campo comum.
3. **Poder.** Reporto 2·σ_Δ como a menor diferença detectável. Se 2·σ_Δ > 20 m/a, a faixa "não tem
   poder" para mudanças da ordem do sinal médio, mesmo sem detecção.
4. **Fragilidade** pela regra da L5: −DH/Dt e −⟨H∇·v⟩ com sinais opostos e ambos > 20 m/a. Uma
   faixa frágil em qualquer período tem a conclusão rebaixada para "indício".
5. **Mudança de fluxo.** Se Δ só aparece com a divergência por período, a mudança está no fluxo,
   não no derretimento. Nesse caso reporto as duas versões.
6. **Controle.** A TEIS passa pelo mesmo cálculo. Uma mudança na TEIS do mesmo tamanho que a da
   língua indica artefato comum (firn, SMB, amostragem) e anula a conclusão sobre a língua.

## Resultado L5c (2026-12-08; critérios inalterados)

`pipeline/L5c_origem_por_periodo.py`; tabelas `outputs/tables/L5c_faixas.csv` e `L5c_delta.csv`;
figura `outputs/figures/fig_L2_lingua_periodos` (`R/fig_lingua_periodos.R`).

**Amostra.**
- p1: 301 mil segmentos de origem coerente, 22 RGT.
- p2: 389 mil segmentos (1,44 M advectados até 2021,5), 24 RGT.
- Células de língua com a correção: 341 em p1 e 251 em p2. Todas as faixas passam o critério 1
  (≥ 44 células e todas as réplicas definidas).

Valores com a correção do L3b e a velocidade do período, em m/a. Δ = p2 − p1; σ_Δ vem do jackknife.

| faixa | p1 2019,0–21,5 | p2 2021,5–24,0 | Δ | 2σ_Δ | z | Δ nas outras 3 versões | frágil (p1/p2) |
|---|---|---|---|---|---|---|---|
| 0–5 km | 73 | 58 | −15 | 40 | −0,7 | −18, +10, +6 | não/não |
| 5–10 km | 57 | 49 | −8 | 67 | −0,2 | −25, −4, −21 | sim/— |
| 10–20 km | 29 | 46 | +16 | 43 | +0,8 | −9, +17, −9 | sim/sim |
| ≥ 20 km | 4 | 23 | +19 | 76 | +0,5 | +18, +20, +20 | sim/— |
| língua (d ≥ 0) | 44 | 45 | +1 | 28 | +0,1 | −10, +9, −2 | sim/— |
| TEIS (controle) | 11 | 3 | −8 | 13 | −1,3 | −8, −6, −5 | não/não |

Leitura pelos critérios:
1. **Nenhuma mudança detectada.** Nenhuma faixa nem a língua inteira chega a |z| > 2 em qualquer
   versão. O maior valor é |z| = 0,9 na língua e 1,5 na TEIS.
2. **O sinal de Δ não é estável entre versões.**
   - Em 0–5 km, Δ é negativo com a correção (−15 e −18) e positivo sem ela (+10 e +6).
   - Em 10–20 km, Δ muda de sinal com o campo de velocidade (+16 com a velocidade do período, −9
     com o campo comum). A mudança do fluxo entre os períodos pesa tanto quanto qualquer mudança
     do derretimento (critério 5).
   - Só ≥ 20 km tem sinal estável (+18 a +20), mas com 2σ_Δ = 76.
3. **Poder baixo.** A menor diferença detectável (2σ_Δ) é:
   - 28 m/a na língua inteira (18–28 entre versões);
   - 40 m/a em 0–5 km;
   - 43–76 m/a nas demais faixas.

   Uma queda ou um aumento de ~50 % no derretimento médio (~20 m/a) não seria detectado em
   nenhuma faixa. Só a língua inteira, na versão sem correção e com o campo comum, chega a
   2σ_Δ = 18.
4. **Controle.** A TEIS também cai (−5 a −8 m/a, z −1,2 a −1,5). A diferença tem o mesmo tamanho
   das flutuações da língua e não é significativa. Variação dessa ordem pode ser comum aos dois
   períodos (SMB, firn, amostragem). Não há mudança na língua contra a qual compará-la.
5. **Limitação do jackknife.** Com G = 5, cada σ_jk tem 4 graus de liberdade (erro relativo
   ~35 %), e alguns valores saem muito pequenos: 0,5 m/a na TEIS p2 e 1,6–2,1 em 10–20 km p1. A
   conclusão resiste: com σ_Δ pela metade, o maior |z| da língua seria 1,8.
6. **Diferença em relação à L5 total.** Em p1, ≥ 20 km dá 4 m/a (total 2019–24: 18) e a TEIS
   dá 11 m/a (total: 5,8). Janelas de 2,5 anos espalham mais o a6; o desvio cabe no σ_jk.

**Conclusão L5c.** Com o ICESat-2 e este desenho, não há mudança detectável no derretimento basal
da língua coerente entre 2019,0–2021,5 e 2021,5–2024,0. O limite de detecção é de ~30–40 m/a perto
da linha e ~20–30 m/a na língua inteira. Isto é ausência de poder, não evidência de derretimento
constante: a pergunta "o derretimento mudou com a desintegração?" fica sem resposta com estes
dados. Mudanças menores que ~50 % do sinal médio estão abaixo do que dá para ver.

---------------------------------------------------------------------------------------------
## Fase 2 — fendas, mélange e derretimento por outros caminhos (critérios escritos em 2026-12-08, antes de rodar)

Pedido do usuário: conclusões melhores sobre a zona de fendas e o fraturamento do mélange, e uma
estimativa melhor do derretimento basal "de alguma forma". Tudo com dados já no disco, sem
download novo:
- ATL06 r007 da plataforma, 2018–2026, com as variáveis de rugosidade;
- ATL03 em caixas de 5 m (9 RGT, ~30 ciclos, etapa 30a);
- ITS_LIVE anual 2018–2025;
- caixa de balanço das D26/D27.

Nenhuma conclusão do projeto pai entra; limiares são escolhidos aqui e declarados.

### L6a — base ATL06 da caixa, 2018–2026
Extração de todos os segmentos (quality 0 e 1) dentro da caixa da língua (L2), com t (ano juliano
desde 2018), fb = h_li − tide_ocean − dac − geoid_h − MDT (mesma convenção do L2) e as variáveis
de rugosidade: h_rms_misfit, h_robust_sprd, n_fit_photons, w_surface_window, x_atc, forte. Fill
(|h_li| ≥ 1e4, |geoid| ≥ 200, |tide| ≥ 50, |dac| ≥ 5) vira NaN.

### L8 — derretimento por outros caminhos
1. **Curva m(d) = m∞ + A·exp(−d/L).**
   - Ajuste por mínimos quadrados nas células da língua (L5 total, com e sem correção). Dá m na
     linha (m∞ + A), o comprimento L e a média 0–5 km.
   - σ por jackknife de grupos de RGT (rgt mod 5, mesmo esquema da L5c).
   - Aplicado a p1 e p2 da L5c: a mudança de A tem mais poder que as faixas?
   - Critério: a curva vale se L tiver IC finito (σ_L < L) e o resíduo por faixa for < σ da faixa.
2. **Verificação independente pela caixa euleriana (D27).** M_b do tronco (R_M = 5 km, H medido
   pelo ICESat-2) dividido por ρ_i × área flutuante da caixa, onde 0 < d ≤ 5 km (geometria.nc).
   - Comparo com a faixa 0–5 km da L5 (45–71 m/a).
   - Concordância se a diferença for menor que a soma dos σ. Os dois métodos compartilham só o
     ICESat-2: a caixa é euleriana com fluxo de porta; a L5 é lagrangiana com ∇·v local.
3. **Correção das fendas** (L6, critério 5) aplicada às faixas, se não for desprezível.

## Resultado L8 — derretimento por outros caminhos (2026-12-08)

`pipeline/L8_derretimento_alternativo.py`; `outputs/tables/L8_curva.csv`, `L8_curva_delta.csv`,
`L8_caixa.csv`.

**Achado de amostragem.** A L5 não tem nenhuma célula a menos de 2 km da linha e só 4 entre 2 e
3 km (a d mediana das parcelas). A "faixa 0–5 km" é na prática 3–5 km. A regra "origem coerente
flutuante em 2019" exclui o gelo que cruza a linha durante o período, e a 2–4 km/a ele sai dos
primeiros km em menos de um ano. **O primeiro 1–2 km depois da linha não é medido pela L5.**

**1. Curva m(d)** (versão com correção, total 2019–24, 462 células):
- m(d) = 15 ± 9 + 84·exp(−d / 8,0 ± 3,3 km);
- média 0–5 km = 77 ± 12 m/a; média 0–20 km = 45 ± 4 m/a;
- passa o critério (σ_L < L; resíduo por faixa < σ da faixa).

Limites:
- m(0) = 98 ± 23 m/a é extrapolação abaixo de 2 km, sem dado. A média 0–5 km também se apoia nela.
- Sem a correção de espessura, a curva não passa (L = 25 ± 30 km).
- p1 e p2: Δ(média 0–5 km) = −40 ± 29 (z −1,4) e Δ(média 0–20 km) = −2 ± 21 (z −0,1). Nenhuma
  mudança detectada, como na L5c. A curva não ganha poder.

**2. Caixa euleriana (D27) × L5 no mesmo setor e faixa (0 < d ≤ 5 km):**

| setor | caixa (H medido) | L5 com correção | L5 sem | área L5 / área da caixa |
|---|---|---|---|---|
| tronco (setores 0–7) | **137 ± 15 m/a** (47,6 Gt/a; 380 km²) | 65 ± 6 | 39 ± 5 | 106 / 380 km² |
| TEIS e leste | **25 ± 3 m/a** (12,8 Gt/a; 563 km²) | 40 ± 6 | 13 ± 1 | 32 / 563 km² |

- **TEIS: concorda.** A caixa cai entre as duas versões da L5.
- **Tronco: discorda por 2–3,5×.** A L5 extrapolada para a área da caixa daria 13–22 Gt/a, contra
  47,6 da caixa.
- **Causas verificadas:**
  - Mélange e gelo desintegrado na caixa **não explicam**: a faixa de 0–5 km do tronco é 89–95 %
    gelo coerente em todos os ciclos de 2019–23 (bordo livre mediano ~95 m).
  - **Amostragem explica parte:** a caixa inclui o primeiro 1–2 km, que a L5 não mede e onde a
    curva extrapola ~100 m/a.
  - Mesmo com a curva (77 ± 12), sobra uma diferença de ~60 m/a (~2σ).
  - A caixa é sensível à espessura da porta: com H do BedMachine dá 37 Gt/a (106 m/a), não 47,6.
    Resta a pergunta sobre os 10 km apoiados da caixa: o controle apoiado passou, mas fica a 11–19 km
    da linha.
- **Leitura honesta.** No tronco, perto da linha, o derretimento fica entre ~65 m/a (L5, parcelas a
  3–5 km) e ~140 m/a (caixa, 0–5 km inteiro). Os dois métodos apontam para mais de 60 m/a. O
  primeiro km depois da linha, onde Milillo et al. 2019 e os modelos põem o máximo, é exatamente o
  que o ICESat-2 lagrangiano não alcança.

## L9 — parcelas que cruzam a linha de aterramento (critérios escritos em 2026-12-08, antes de rodar)

**Pergunta.** O derretimento no primeiro 0–3 km depois da linha: a L5 não mede ali (D39), e a caixa
dá 137 m/a no tronco.

**Mudança em relação à L5.** A origem da parcela continua sendo a posição em 2019,0 (x19), mas
passa a valer gelo **apoiado** em 2019 a até 10 km a montante da linha de 2019, além do gelo
coerente flutuante. Só entram os segmentos **flutuantes** no momento da medida (d ≥ 0 à linha do
próprio ano), coerentes (L4), com h_eq e a correção do L3b em 0–5 km. O ajuste da parcela usa só
as observações depois de ela cruzar a linha.

**Duas exigências de duração do ajuste:**
- ≥ 2 anos (Meng, principal);
- ≥ 1 ano (sensibilidade para perto da linha). Com 2–3 km/a, 2 anos de trajetória são 4–6 km: o
  ajuste mistura distâncias, e a resolução lagrangiana perto da linha é ~v·T.

**Faixas finas** pela d mediana da célula: 0–1, 1–2, 2–3, 3–5, 5–8, 8–12 e 12–20 km, no tronco
(setores 0–7 da caixa) e na língua (v ≥ 1.000 fora da TEIS). σ por jackknife de grupos de RGT.

**Critérios:**
1. **Faixa medida.** Uma faixa só conta com ≥ 10 células nas duas durações e σ_jk < 50 % do valor.
2. **Física da zona de flexão.** Em d < 3 km o gelo não está em equilíbrio hidrostático (β de maré
   0 → 1 em 2–3 km). O h_eq ali depende da correção do L3b, validada em 2 voos. Toda faixa < 3 km é
   "condicional à correção". Reporto também a versão sem correção como limite.
3. **Contra a caixa.** A média do tronco em 0–5 km, ponderada pela área (faixas 0–1 … 3–5 com peso
   igual por km de distância), é comparada com 137 ± 15 m/a. Concorda se |dif| < σ_caixa + σ_L9.
   Se o L9 der < 100 m/a com σ < 15, a caixa fica como o método em dúvida no tronco; se der
   > 110 m/a, a L5 subestimava por falta de amostragem.
4. **Monotonia.** Se m nas faixas < 3 km não superar o de 3–5 km, o máximo junto à linha não é visto
   pelo ICESat-2, seja por resolução, seja por física.

## Resultado L9 — parcelas que cruzam a linha (2026-12-08)

`pipeline/L9_travessia_linha.py`; `outputs/tables/L9_faixas.csv`, `L9_0a5km.csv`. Amostra: 701 mil
segmentos flutuantes, 47 % de parcelas que estavam apoiadas em 2019.

Tronco, ajuste ≥ 2 anos, em m/a (com / sem a correção do L3b):

| faixa | células | m | σ_jk | −DH/Dt | −⟨H∇·v⟩ | H |
|---|---|---|---|---|---|---|
| 0–1 km | 191 | **81 / 87** | 7 / 11 | +96 | −15 | 940 m |
| 1–2 km | 93 | 72 / 82 | 17 / 21 | +98 | −27 | 880 m |
| 2–3 km | 93 | 63 / 66 | 27 / 28 | +103 | −41 | 785 m |
| 3–5 km | 195 | 77 / 56 | 7 / 11 | +109 | −33 | 770 m |
| 5–8 km | 133 | 69 / 44 | 10 / 5 | +100 | −32 | 590 m |
| 8–12 km | 91 | 48 / 42 | 7 / 7 | +89 | −42 | 545 m |
| 12–20 km | 97 | 33 / 32 | 4 / 3 | +69 | −37 | 465 m |
| **0–5 km, ponderado** | — | **74 ± 7 / 69 ± 9** | | | | |

TEIS, 0–5 km: 23 ± 5 com correção e 19 ± 5 sem. As faixas < 3 km têm < 25 células e não passam o
critério 1 isoladamente.

Leitura pelos critérios:
1. **Faixa medida.** No tronco, todas as faixas têm ≥ 90 células e σ_jk < 50 %; 2–3 km fica no
   limite (σ 26 de 63). Duração ≥ 1 ano e ≥ 2 anos dão o mesmo resultado: a duração mediana do
   ajuste é 3,3–4,6 anos nos dois casos.
2. **Zona de flexão.** Abaixo de 3 km, com e sem correção concordam (81/87, 72/82, 63/66). O
   resultado não depende da correção do L3b ali. A hidrostática na zona de flexão continua sendo
   uma suposição: se a superfície fica abaixo do equilíbrio por apoio no leito, H e DH/Dt ficam
   enviesados de modo não medido.
3. **Contra a caixa.** L9 dá 74 ± 7 (69 ± 9 sem correção) contra 137 ± 15 da caixa, uma
   diferença de 63 maior que σ_caixa + σ_L9 = 22. **Não concorda.** Pela regra declarada (< 100 com
   σ < 15), **a caixa é o método em dúvida no tronco**. Na TEIS, L9 dá 19–23 e a caixa 25 ± 3:
   concordam.
4. **Monotonia.** O máximo fica junto à linha (81–87 a 0–1 km). Com correção, o perfil é quase
   plano até 5 km (~75) e depois cai; sem correção, cai já a partir de 2 km. A escala de
   decaimento continua ~8–10 km.

**Consequências:**
- A "faixa 0–5 km" da L5 (45–71) subestimava o tronco porque não amostrava o gelo que cruza a
  linha. O valor medido é **70–87 m/a nos primeiros 5 km do tronco**.
- A caixa euleriana dá ~1,8× mais no tronco. Suspeitas, em ordem:
  1. a espessura da porta de terra (BedMachine 10 km a montante) e a velocidade ITS_LIVE nela, num
     tronco que acelera;
  2. dM/dt euleriano numa caixa fixa onde a linha migra;
  3. o comprimento da caixa.

  Sem essa verificação, a caixa não deve ser usada como número do tronco.

## Fase 3 — revisão de regras, exclusões e limites (critérios escritos em 2026-12-08, antes de rodar)

Pedido: rever regras e critérios, recuperar dado excluído sem justificativa física, permitir dado
novo. Regra desta fase: **nenhum limiar é afrouxado para um teste passar.** Pode-se (1) remover
uma exclusão sem justificativa física, (2) acrescentar dado, (3) redesenhar um teste mal desenhado,
com o critério novo escrito aqui antes de rodar. Os resultados antigos ficam registrados acima.

### Auditoria das exclusões

| # | regra atual | onde | o que exclui | justificativa física? | ação |
|---|---|---|---|---|---|
| A1 | t < 2024,0 | base `meng_twgt/pontos` (herdada do m40, T_FIM) → L4, L5, L5c, L8, L9 | 2024,0–2026,72: 33 % dos ciclos (23–33) | não; era o fim da réplica de Meng | base nova L10 do L6a, 2019,0–2026,72 |
| A2 | velocidade só 2019–2022 | `m40._vel_campos` | ITS_LIVE 2023–2025 (o arquivo tem até 2025) | não; a TEIS dobrou de velocidade no período | usar 2019–2025 |
| A3 | SMB RACMO 2019–22 + GEMB 2023; FAC IMAU até 2023,98 | `m40.smb_e_firn` | forçantes depois de 2024 | não | FAC: IMAU até 2023,98 e, depois, IMAU(2023,98) + anomalia GEMB; mantida constante após 2025,96 (fim do GEMB). SMB: GEMB + viés RACMO−GEMB 2019–22. Sensibilidade: FAC só GEMB |
| A4 | origem: apoiada a ≤ 10 km da linha de 2019 ou coerente a montante pela frente IceLines | L9, L2 | em 2024–26, o gelo junto à linha estava a 10–25 km a montante em 2019; IceLines acaba em 2024,1 | não | origem no início de cada período; apoiada até 30 km ou coerente ligada ao gelo apoiado (regra sem frente, abaixo) |
| A5 | RGT presente em ≥ 50 % dos ciclos; só feixes fortes; só anos com 4 trimestres | L7 | 15 de 36 RGT, metade dos feixes, 2018 e 2026 | não; os efeitos fixos já tratam a composição | todas as RGT, todos os feixes (feixe forte/fraco como efeito fixo), efeito fixo de trimestre |
| A6 | detector de fendas = assimetria de contagem negativo/positivo ≥ 3 | L6 | — (reprovou) | teste mal desenhado: ondulação e fenda dão picos dos dois sinais | teste de forma (abaixo) |
| A7 | velocidade S1 da TEIS = mediana de \|v\| bruto, sem corregistro, até jan/2024 | verificação da TEIS | dez/2024–fev/2026; offset entre cenas | não | pares novos e offset pela componente transversal |
| A8 | quality = 0; n ≥ 30; duração ≥ 2 a; σ(a6) ≤ 0,5; corte 15 m/3σ | ajuste de Meng | — | sim (qualidade e estabilidade do ajuste) | **mantidos** |

### L10 — base 2019–2026 (dado existente, reprocessamento)

`L6a_atl06.parquet`, quality 0, todos os feixes, valores de preenchimento removidos (\|h_li\| <
10⁴, \|maré\| < 100, \|DAC\| < 10, \|geoide\| < 200). h = h_li − tide_ocean − dac; mesma
classificação coerente do L2 (F 15 m, L 3 km); d à linha InSAR do ano (2026 usa 2025); FAC (A3);
correção do L3b em 0–5 km.

**Critério L10-1 (consistência).** Em 2019,0–2023,99 a base nova e a L4 devem ter o mesmo número
de segmentos coerentes por passe (RGT × ciclo × feixe) com diferença ≤ 2 % em ≥ 95 % dos passes,
e mediana de \|Δfb\| < 0,05 m entre vizinhos mais próximos (< 10 m). Se falhar, paro e explico.
**L10-2 (velocidade).** Reporto o deslocamento das posições de 2019 entre a velocidade 2019–22 e a
2019–25 (mediana, p95). Se p95 > 2 km, recalculo o L9 2019–24 com a velocidade nova para que a
comparação entre períodos não misture mudança de velocidade com mudança de derretimento.

### L11 — derretimento por período e mudança detectável

Períodos p1 [2019,0; 2021,5), p2 [2021,5; 2024,0), p3 [2024,0; 2026,72]; total [2019,0; 2026,72].
Origem no início do período (T_ref); advecção RK2 com ITS_LIVE 2019–2025. A origem vale se, em
T_ref, a parcela está **apoiada** (d < 0, até 30 km a montante, linha do ano de T_ref) ou em
**célula coerente ligada ao gelo apoiado**: células de 1 km com ≥ 80 % de segmentos coerentes nos
ciclos a ±0,5 a de T_ref, componentes 8-conexas da união (coerentes flutuantes ∪ apoiadas) que
contêm célula apoiada. Só segmentos flutuantes (d ≥ 0) entram no ajuste. Ajuste, faixas, setores e
jackknife como no L9. Divergência: média ITS_LIVE dos anos do período (p1 2019–21, p2 2021–23,
p3 2024–25; total 2019–25).

**L11-0 (a regra sem frente).** Em 2019 (ciclos 2–3), a regra nova e a regra IceLines do L2 devem
concordar em ≥ 90 % das células coerentes. Se não, uso a regra IceLines em p1–p2 e declaro p3.
**L11-1 (faixa medida).** Como L9: ≥ 10 células e σ_jk < 50 % de m.
**L11-2 (mudança detectável).** Δ = m(p_b) − m(p_a) por faixa e no tronco 0–20 km; σ_Δ = jackknife
da diferença pareada (mesmos grupos de RGT nos dois períodos). Mudança detectada se \|Δ\| > 2σ_Δ
**e** o sinal se mantém com e sem a correção do L3b **e** com a divergência fixa (média 2019–25).
Reporto o limite de detecção 2σ_Δ por faixa (antes: 28 m/a na língua toda, 40–76 por faixa).
**L11-3 (total contra L9).** m do total 2019–26 em 0–5 km do tronco concorda com o L9 (74 ± 7) se
\|dif\| < σ_L9 + σ_L11; se não, a diferença é atribuída a p3 ou à velocidade (L10-2), e digo qual.
**L11-4 (p3 sem forçante).** Após 2025,96 a FAC é mantida; reporto o efeito: refaço p3 só até
2025,96 com duração ≥ 1,5 a. Se m de 0–5 km mudar mais que σ_jk, p3 fica "condicional à FAC".

### Fora desta fase (registrado)
- Caixa do tronco (suspeitas do L9) e radar USAP-DC 601860: só depois do L11, se ainda houver
  conflito entre caixa e lagrangiano.

### Adendo da fase 3 — duas exclusões e um erro achados durante o L10 (registrado antes de corrigir)

**L10-1 reprovado, com causa achada.** Em 2019–2023,99 a base nova tem 3,53 milhões de segmentos
coerentes contra 2,68 milhões da L4. Todos os 2,68 milhões da L4 estão na base nova, com fb
idêntico (mediana \|Δfb\| = 2·10⁻⁶ m; FAC e h_eq idênticos). Os extras vêm de uma exclusão
herdada (A9): o pai recortou os pontos (`40_meng_replica.estagio_pontos`) numa caixa feita da
língua rápida + 12 km. Isso cortou da caixa da LINGUA a faixa oeste (x < −1619 km) e a leste
(x > −1505 km, parte da TEIS): 1,3 milhão de segmentos de qualidade 0. Não há razão física para o
corte. A base L10 fica como está e o critério L10-1 é registrado como reprovado por essa causa.
L10-2: deslocamento das posições de 2019 com a velocidade 2019–25 tem mediana 4 m e p95 117 m;
o L9 não precisa ser refeito por causa da velocidade.

**Erro A10 — a linha InSAR não cobre a caixa em todos os anos.** Comprimento de linha na caixa:
2019: 382 km; 2020: 379; 2021: 540; **2022: 55**; 2023: 4.448 (muitos fragmentos);
**2024: 119**; 2025: 343. Contra a mediana 2019–21 numa grade de 1 km, a distância à linha de
2022, 2023 e 2024 erra por +38 a +72 km em 74–100 % da TEIS e por > 2 km em 64–67 % do tronco
(2022, 2024). Como a L4 já usava a linha de 2022 e 2023, **o L4, o L5, o L5c, o L8 e o L9 têm d
errado nos segmentos de 2022–23**. Isso afeta a faixa da célula (mediana de d), o "flutuante"
(d ≥ 0) e onde a correção do L3b é aplicada.

Correção (linha composta): para o ano a, as partes da linha de a; depois, em ordem de distância no
tempo (a ± 1, a ± 2, … dentro de 2016–2025), as partes do ano b que ficam a mais de 5 km da linha
já montada. **Critério A10:** com a linha composta, a fração da grade (tronco e TEIS, \|d\| < 20 km)
com \|d_a − d_ref\| > 10 km fica < 2 % em todo ano. Migração real da linha nessa escala em 6 anos não
é plausível na Thwaites (retrocesso documentado de ≤ 1–2 km/a). Se passar, refaço a base e
acrescento ao L11 um período "p12" = [2019,0; 2024,0), origem 2019, para comparar diretamente com o
L9 antigo e medir o efeito do erro A10.

## Resultado A10 — linha composta (2026-12-08)

`L10_base_2026.linhas_compostas` (em raster de 100 m: a versão vetorial estourou a memória com os
25 mil fragmentos de 2023); `outputs/tables/L10_linha_composta.csv`. Fração da grade com
\|d_a − d_ref\| > 10 km (antes → composta):

| ano | tronco | TEIS |
|---|---|---|
| 2019 | 0,4 % → 0,6 % | 1,3 % → 1,9 % |
| 2022 | **41 %** → 0,8 % | **100 %** → 1,7 % |
| 2023 | 0,7 % → 0,7 % | **74 %** → 2,0 % |
| 2024 | **30 %** → 0,8 % | **74 %** → 3,4 % |
| 2025 | 0,3 % → 0,8 % | 3,2 % → 3,4 % |

**Critério A10: passa no tronco em todos os anos; na TEIS reprova por pouco em 2023–2025
(2,0–3,4 % contra < 2 %).** O resíduo na TEIS tem o mesmo nível da linha de 2025 sem composição
(3,2 %), que já cobre a TEIS inteira. Vem portanto de diferenças reais entre as linhas de cada ano
(pontos de ancoragem que aparecem num ano e não noutro), não de falta de cobertura. Sigo com a
linha composta, que corrige o erro principal (74–100 % → 2–3 %), e declaro que ~3 % das células da
TEIS em 2023–25 podem ter faixa de distância errada.

## Resultado L11-0 — regra de origem sem frente (2026-12-08)

A regra sem frente concorda com a regra IceLines em **70,6 %** de 1.696 células coerentes de 2019
(só a nova: 237; só IceLines: 261). **Reprovada** (< 90 %). Como escrito, o L11 usa a regra IceLines
nas células que o L2 cobre: ciclos 2–22, até 2023,99. Em T_ref = 2024,0 a janela de ±0,5 a só tem os
ciclos 20–22 (2023,6–2024,0), metade da janela: **p3 declarado**. Nas faixas oeste e leste que o L2
não cobre (A9), uso a regra sem frente.

## Resultado L11 — derretimento por período 2019–2026 (2026-12-08)

`pipeline/L11_derretimento_periodos.py`; `outputs/tables/L11_faixas.csv`, `L11_delta.csv`.
Base L10 com a linha composta (A10). Origem: regra IceLines (L11-0 reprovou a sem frente) ou
apoiada até 30 km. Velocidade ITS_LIVE 2019–25. m ± σ_jk (células), divergência do período, em m/a.

Tronco (com correção / sem):

| faixa | p1 2019–21,5 | p2 2021,5–24 | p3 2024–26,7 | p12 2019–24 | total 2019–26,7 |
|---|---|---|---|---|---|
| 0–1 km | 76±27 / 85±21 | **10±15 / 16±15** | 79±25 / 115±21 | 68±17 / 74±17 | 91±9 / 98±11 |
| 0–5 km pond. | 74±17 / 65±15 | 54±17 / 53±14 | 68±14 / 62±13 | **73±11 / 70±10** | **84±8 / 78±4** |
| 3–8 km | 81±9 / 50±12 | 73±14 / 53±10 | 76±9 / 44±8 | 72±8 / 52±4 | 76±7 / 55±4 |
| 8–20 km | 34±4 / 31±2 | 48±9 / 45±10 | **16±9 / 15±8** | 46±6 / 42±5 | 40±4 / 35±4 |
| 0–20 km | 65±10 / 53±11 | 52±13 / 47±10 | 55±7 / 53±9 | 65±9 / 60±8 | 71±7 / 66±6 |

TEIS (com / sem): 0–20 km p1 17±5 / 13±2; p2 11±3 / 9±3; p3 9±1 / 6±2; total 10±3 / 9±3.
3–8 km: p1 34±7 / 18±2; p2 16±3 / 10±1; p3 18±7 / 1±2.

**L11-3 (total contra L9). Concorda.** O tronco a 0–5 km dá 84 ± 8 (78 ± 4 sem correção) contra
74 ± 7 do L9: diferença 10 < 15. O p12, que repete a janela do L9 (2019–24) com a linha corrigida
e as faixas A9, dá **73 ± 11 / 70 ± 10**, igual ao L9. **O erro A10 e o corte A9 não mudaram o
número do tronco.**

**L11-2 (mudanças detectadas: \|Δ\| > 2σ_Δ, sinal igual com/sem correção e divergência p/f):**
1. **Tronco 8–20 km, p3 − p2: −32 ± 10 m/a (z = −3,3)**; p3 − p1: −19 ± 9 (z = −2,1); 8–12 km
   p3 − p2: −23 ± 4 (z = −5,2). Vem do adelgaçamento lagrangiano: −K·a6 cai de 76–85 (p1, p2)
   para 32 m/a (p3); a divergência quase não muda. H mediano cai de 524 para 421 m.
2. **TEIS, p2 − p1: 0–20 km −6 ± 2 (z = −2,6); 3–8 km −17 ± 5 (z = −3,5).** O derretimento da TEIS
   cai entre 2019–21 e 2021–24, e não se recupera em p3.
3. **Tronco 0–1 km: p2 − p1 = −66 ± 19 (z = −3,5) e p3 − p2 = +70 ± 27 (z = +2,6).** Passa o
   critério, mas **não interpreto**. É uma queda e volta só na faixa de 1 km, dentro da zona de
   flexão, onde a hidrostática não vale; a faixa vizinha 1–2 km não mostra nada (p2 63 ± 46). A
   queda vem de −K·a6 (77 → 33) e da divergência (−2 → −25). Tem cara de artefato de origem ou
   de linha em 2021,5.
- **Não detectado:** tronco 0–5 km e 0–20 km em qualquer par. **Limite de detecção (2σ_Δ)** no
  tronco 0–20 km: 35 (p2−p1), 18 (p3−p2), 19 (p3−p1) m/a; no 0–5 km: 47, 19, 33. Na TEIS 0–20 km:
  5–9 m/a. Antes (L5c): 28 na língua inteira.

**L11-4 (p3 sem forçante): p3 fica condicional.** Cortado em 2025,96 (duração ≥ 1,5 a), o tronco
0–5 km cai de 68 ± 14 para 28 ± 10, mais que σ_jk. Este teste não separa o efeito da FAC mantida do
efeito de uma janela mais curta (1,96 contra 2,73 anos, 40 % menos células). Na TEIS 0–20 km, p3 e
p3c concordam (9 e 7). A queda do tronco a 8–20 km aparece também no p3c (10 ± 3).

**Limitações próprias do p3:** a velocidade de 2025 vem só do ITS_LIVE, e o S1 (L12) só verificou
o canto da TEIS. Advecção errada desalinha as parcelas e enviesa a6. A origem de 2024,0 só tem
metade da janela de ciclos.

## L13 — diagnóstico da caixa euleriana do tronco (critérios escritos em 2026-12-08, antes de rodar)

Situação: caixa D27 no tronco 47,6 ± 5,3 Gt/a sobre 380 km² (d_uni 0–5 km) = 137 ± 15 m/a; o
lagrangiano (L9/L11) dá 74–84 m/a, cerca de 28 Gt/a na mesma área. Faltam ~20 Gt/a. O M_b da caixa
é resíduo de dois fluxos grandes (~113 entram, ~98 saem na caixa de 3 km). É análise sobre dado
existente, mais reprocessamento da caixa com sub-caixas.

**T1 — área flutuante verdadeira.** A caixa usa d à **união** das linhas 2019–25. Entre a linha
mais recuada e a mais avançada, parte do gelo flutuante tem d_uni < 0 e fica fora dos 380 km², mas
seu derretimento entra no M_b. Meço, nas células da caixa do tronco (−10 ≤ d_uni ≤ 5 km), a área
com d ≥ 0 pela linha composta de cada ano (média 2019–25). Se a área verdadeira for maior que
380 km² por um fator f, a caixa em m/a cai para 137/f.

**T2 — sub-caixa apoiada.** Mesma máquina do `28b` (alturas, γ, fluxos, H da porta, K_S1), só que
a caixa vai de −10 a −3 km (d_uni) no tronco. Gelo apoiado não tem derretimento basal relevante
(< 1 m/a), então espero M_b ≈ 0. Se \|M_b\| > 2σ e > 5 Gt/a, há desequilíbrio na parte apoiada
(porta de terra, H do BedMachine, ITS_LIVE ou dM/dt euleriano) que a caixa principal atribui ao
derretimento da plataforma. Corrijo a caixa principal pela diferença e comparo de novo com o L9:
**concorda se \|dif\| < σ_caixa + σ_L9**. Sub-caixa de controle simétrica: −3 a +5 km (a parte
junto à linha). σ por bootstrap de RGT com 50 réplicas (menos que as 200 da D27, declarado).

**Regra de decisão.**
- T1 + T2 fecham a diferença: a caixa é consistente e o número do tronco é o lagrangiano.
- Não fecham: a diferença fica como incerteza estrutural declarada, e o tronco é reportado como
  intervalo entre os métodos.

## Resultado L13 — caixa do tronco (2026-12-08)

`pipeline/L13_caixa_subcaixas.py` (ganchos CAIXAS_EXTRA/LIMITES no `28b`; o padrão não muda);
`outputs/tables/L13_T1_area.csv`, `outputs/tables/L13/caixa_resumo_L13.csv`.

**T1 — a área estava errada.** Na caixa do tronco, **404 km² têm d_uni exatamente 0**: a união
rasterizada (500 m, all_touched) das linhas 2019–25 cobre uma área inteira, e só as linhas de 2023
(o enxame de fragmentos) respondem por 336 km². Essas células entram no M_b (−10 ≤ d ≤ 5 km
inclui o 0), mas não nos 380 km² (d_uni > 0) que o L8 usou para converter Gt/a em m/a. A área
flutuante pela linha composta de cada ano é 571–665 km² (média 604), fator f = 1,59.
**Caixa do tronco: 137 ± 15 → 86 ± 10 m/a.**

**T2 — sub-caixas (porta de mar do BedMachine; 50 réplicas).**

| caixa | área | entra (terra) | sai (mar) | lateral | dM/dt | M_b (Gt/a) |
|---|---|---|---|---|---|---|
| apoiada −10 a −3 km | 763 km² | 97,9 | 101,0 | −1,7 | −1,4 | **0,7 ± 4,0** |
| junto à linha −3 a +5 km | 1.164 km² | 85,3 | 68,0 | −12,4 | −2,2 | **33,0 ± 5,5** |
| RM5_tronco inteira | 1.927 km² | 97,9 | 68,1 | −0,1 | −3,7 | 35,4 ± 5,3 |

A RM5_tronco reproduz exatamente o cenário "BedMachine extrapolado" da D27 (35,4). A porta de mar
medida pelo ICESat-2 (D27) acrescenta +12,2 (47,6 Gt/a).
- **Critério T2: passa.** A parte apoiada fecha em zero (\|M_b\| < 2σ e < 5 Gt/a). A porta de terra,
  o H do BedMachine apoiado, o ITS_LIVE e o dM/dt euleriano não criam desequilíbrio.
- O derretimento está todo na sub-caixa junto à linha (33 de 35 Gt/a).

**Decisão pela regra.** T1 fecha a diferença:
- com a porta de mar medida, 47,6 Gt/a ÷ 604 km² = **86 ± 10 m/a**;
- com o BedMachine, 35,4 ÷ 604 = **64 ± 10 m/a**.

O lagrangiano dá 74 ± 7 (L9), 73 ± 11 (p12) e 84 ± 8 (total 2019–26): **concorda com os dois
cenários** (\|dif\| < σ_caixa + σ_L). **A caixa não estava errada no fluxo: estava errada na área.**
O número do tronco fica 64–87 m/a em 0–5 km por dois métodos independentes.

**Consequência para a D26/D27.** Os totais em Gt/a não mudam. Mas "R_M = 5 km" mede 5 km a partir
da **borda externa** de uma faixa de linhas de ~400 km² no tronco, e não a partir da linha de um
ano. Os rótulos de distância da caixa ficam deslocados no tronco, e qualquer conversão para m/a
precisa da área flutuante do ano.

## Radar USAP-DC 601860 — avaliado, não baixado (2026-12-08)

Balco, Campbell e Goehring (2024), doi:10.15784/601860; dez/2019–jan/2020.
- **Onde:** um único sítio de acampamento, 104,74–104,94°W, 75,15–75,24°S, isto é, x ≈ −1563 km,
  y ≈ −414 km. Fica fora da caixa da LINGUA (y ≤ −435 km), a ~2–3 km da linha (lado leste),
  com v ≈ 580 m/a (2019) e 850 m/a (2025).
- **O que tem:** duas linhas de 10 MHz (gz011720, gz-cs011720) em IceRadar .h5 **bruto, sem fundo
  marcado**, mais perfis de 400 MHz (rasos, para segurança). Tudo num zip de 2,3 GB.
- **Acesso:** o download exige reCAPTCHA, que eu não posso resolver; só o usuário pode baixar.
- **Valor:** testaria a espessura hidrostática num único ponto da zona de flexão, depois de marcar o
  fundo à mão no 10 MHz. Não cobre o tronco nem a língua. O L3 (MCoRDS 2009–18) já mediu esse
  erro em muitos pontos, e o L13 mostrou que caixa e lagrangiano concordam sem ele.
  **Prioridade baixa.**

