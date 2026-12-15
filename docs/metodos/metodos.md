# Metodologia: derretimento basal da língua da Geleira Thwaites com ICESat-2

Rascunho de 2026-12-11. Documento de métodos do repositório `thwaites-basal-melt-icesat2`, no mesmo
formato do documento do repositório de adelgaçamento dinâmico (`thwaites-dynamic-thinning/docs/metodos`).
Os critérios de cada etapa foram escritos antes de rodar e estão em `docs/PRE_REGISTRO.md`; as
decisões deste repositório estão em `docs/DECISOES.md` (D35–D41; novas a partir da D56) e as do projeto irmão no registro dele (ponteiro no mesmo arquivo). Os nomes de script abaixo são os atuais (verbo + objeto, sem o identificador); `docs/MAPA_ETAPAS.md` liga cada
identificador (L02…L13) ao nome antigo e ao novo.

## 1. Visão geral

A pergunta é quanto a língua flutuante da Thwaites derrete na base, onde esse derretimento se
concentra em relação à linha de aterramento e se ele mudou entre 2019 e 2026. O cálculo parte da
conservação de massa numa coluna de gelo flutuante que acompanha o escoamento:

    m = SMB/ρi − DH/Dt − H ∇·v

com m positivo para perda na base, SMB o balanço de massa de superfície, DH/Dt a variação de
espessura seguindo a parcela e H∇·v o adelgaçamento por divergência do fluxo. A espessura vem do
bordo livre medido pelo ICESat-2 sob a hipótese hidrostática.

Sequência das etapas:

    base ATL06 da caixa ──► bordo livre fb
          │
          ├──► máscara de gelo coerente (fb, lacunas, comprimento)
          │
          ├──► erro hidrostático contra radar MCoRDS ──► correção corr(d) em 0–5 km
          │
          └──► espessura hidrostática h_eq (FAC, corr(d), linha composta)
                    │
                    ├──► derretimento lagrangiano da língua (advecção RK2, ajuste de Meng, ∇·v)
                    │         ├──► origem por período (2019–21,5 contra 2021,5–24)
                    │         ├──► parcelas que cruzam a linha (0–1 km em diante)
                    │         └──► derretimento por período 2019–2026 e mudança detectável
                    │
                    └──► métodos alternativos: curva m(d) e caixa euleriana com sub-caixas

Convenções:

- Projeção polar estereográfica sul (EPSG:3031); tempo em ano decimal.
- Densidades ρi = 917 kg m⁻³ e ρw = 1028 kg m⁻³; fator hidrostático K = ρw/(ρw − ρi) = 9,261.
- Topografia dinâmica média do oceano MDT = −1,65 m, constante (desvio declarado: o DTU22 não
  estava disponível).
- d é a distância à linha de aterramento do ano, positiva a jusante (flutuante).
- "Tronco" são os setores 0–7 da caixa de balanço do projeto irmão; "língua" é v ≥ 1.000 m/a fora
  da plataforma oriental (TEIS); a TEIS entra como controle.
- Valores em m/a de gelo; incertezas são 1σ.

Seção e scripts:

| seção | script | pasta |
|---|---|---|
| Base ATL06 e bordo livre | `montar_base_atl06.py` | `scripts/preparo` |
| Máscara de gelo coerente | `mascarar_gelo_coerente.py` | `scripts/preparo` |
| Erro hidrostático e correção | `avaliar_erro_hidrostatico.py`, `avaliar_erro_hidrostatico_coerente.py` | `scripts/erro_hidrostatico` |
| Espessura hidrostática e linha composta | `montar_base_espessura.py` | `scripts/preparo` |
| Derretimento lagrangiano da língua | `estimar_derretimento_lingua.py` | `scripts/derretimento` |
| Origem por período | `estimar_derretimento_origem_periodo.py` | `scripts/derretimento` |
| Métodos alternativos | `comparar_metodos_derretimento.py` | `analises/verificacao_independente` |
| Parcelas que cruzam a linha | `cruzar_linha_aterramento.py` | `scripts/derretimento` |
| Derretimento por período 2019–2026 | `estimar_derretimento_por_periodo.py` | `scripts/derretimento` |
| Caixa euleriana e sub-caixas | `dividir_caixa_fluxo.py` | `analises/verificacao_independente` |

## 2. Dados de entrada

| dado | versão | uso |
|---|---|---|
| ICESat-2 ATL06 | r007, 2018–2026,72, extraído pelo projeto irmão | bordo livre, h_eq |
| Velocidade ITS_LIVE | mosaicos anuais 2019–2025 | advecção e ∇·v |
| Radar CReSIS MCoRDS L2 | 84 voos, 2009–2018 | erro da hidrostática |
| Linhas de aterramento InSAR | InSAR_GL_ASE_v02.1, 1992–2025 | d, flutuante ou apoiado |
| Frentes IceLines | Thwaites1/2, 2015–2024,1 | conferência da máscara coerente, regra de origem |
| Limites MEaSUREs | Antarctic Boundaries v2 | recorte da caixa |
| Firn (FAC) | IMAU-FDM até 2023,98; GEMB depois | correção do bordo livre |
| SMB | RACMO 2019–22, GEMB 2023–2025 | termo SMB/ρi |
| Maré oceânica | CATS2008-v2023 via pyTMD (tide_ocean do ATL06) | bordo livre |
| BedMachine Antarctica | v3 | espessura da porta de terra da caixa euleriana |

Não há espessura por radar sobre a língua em 2019–2025: o levantamento aéreo BAS 2019/20 fica 70 a
180 km a montante e o radar terrestre USAP-DC 601860 cobre só o acampamento da zona de aterramento.
Por isso o radar de 2009–2018 serve para medir o erro da hidrostática e não para dar a espessura do
período.

### Insumos e diferenças em relação ao thwaites-dynamic-thinning

Prova: inventário I2b (2026-12-14). Este texto declara a diferença e não decide qual insumo é o correto (memorando M3-j).

- **Velocidade.** Os passos lagrangianos (L03, L03b, L05, L05c, L10) usam o ITS_LIVE de **120 m** (`velocity_itslive_annual.nc`, 2019-01-01 a 2025-01-01, n = 7). A caixa (L13) e o irmão usam o de **480 m** (`itslive_anual_480m.nc`, 2018 a 2025, n = 8).
- **Firn.** L03, L05, L05c, L08 e L09 usam o **IMAU-FDM** 2018–2023; L10 e L11 emendam IMAU-FDM com GEMB. A caixa e o irmão usam o **GEMB**.
- **SMB.** Aqui, RACMO 2018–2022 com GEMB corrigido de viés depois; no irmão, GEMB.
- **Mesmo arquivo.** `gemb_fac_dominio.nc` (2017,04–2025,96, n = 108, 10 km) é o mesmo nos dois repositórios.
- **Efeito sobre a comparação.** A concordância entre o lagrangiano e a caixa do tronco mistura erro de método e diferença de insumos. `SIS_K` da caixa (`config/caixa_fluxo.yaml`) depende da decisão A6, aberta no irmão.

## 3. Base ATL06 e bordo livre

Script `montar_base_atl06.py`. Todos os segmentos ATL06 (quality 0 e 1) dentro da caixa da língua, de
2018 a 2026, com as variáveis de rugosidade (h_rms_misfit, h_robust_sprd, n_fit_photons,
w_surface_window, x_atc, feixe forte ou fraco). O bordo livre é

    fb = h_li − tide_ocean − dac − geoid_h − MDT

Valores de preenchimento viram NaN: |h_li| ≥ 10⁴ m, |geoid_h| ≥ 200 m, |tide_ocean| ≥ 50 m e
|dac| ≥ 5 m. A base usada no derretimento a partir da fase 3 aceita só quality 0, todos os feixes, e
remove os valores de preenchimento com limites um pouco mais largos para maré (100 m) e DAC (10 m).

## 4. Máscara de gelo coerente

Script `mascarar_gelo_coerente.py`. A hidrostática só vale para gelo que flutua como placa contínua; o
mélange e os blocos soltos ficam fora. Para cada passe (RGT, ciclo, feixe):

1. segmento candidato se fb ≥ F, com F = 15 m;
2. candidatos vizinhos se juntam em trechos quando a lacuna entre eles é ≤ 300 m;
3. o trecho é coerente se tiver comprimento ≥ L, com L = 3 km.

A máscara em grade é feita em células de 1 km por ciclo; a célula é coerente quando ≥ 80 % dos
segmentos dela são coerentes. Uma célula "montante" é coerente e fica ligada ao gelo apoiado pela
frente IceLines do ciclo.

Verificações (preregistro, etapa da máscara):

- a frente IceLines cai na transição coerente para não coerente em 16 de 21 ciclos;
- sensibilidade a F (10 e 20 m) e L (2 e 5 km): as áreas e as faixas de derretimento mudam menos
  que a incerteza;
- área coerente mediana de 448 km² na caixa, 274 km² na língua.

## 5. Erro hidrostático e correção

Scripts `hydrostatic_error.py` e `hydrostatic_error_coherent.py`. O radar MCoRDS de 2009–2018 dá a
espessura medida H_r. Em cada ponto de radar (média de 100 m ao longo do voo), a espessura
hidrostática usa a superfície do próprio voo:

    H_h = K·(s − geoide − MDT − maré − FAC)

com s a elevação do voo (WGS84), o geoide EIGEN-6C4 do ATL06 interpolado por IDW, MDT = −1,65 m,
maré CATS2008-v2023 por pyTMD (sem DAC) e FAC média IMAU de 2019. O erro é dH = H_h − H_r em função
de d (distância à linha InSAR do ano mais próximo). Calibração nos voos até 2014, validação nos voos
de 2016–2018; a unidade independente é o voo. A versão coerente acrescenta: fb ≥ 15 m em trecho
contínuo ≥ 3 km do mesmo voo (lacunas ≤ 300 m), dentro do polígono flutuante MEaSUREs, sem anéis de
ilhas no cálculo de d, e exclusão de pontos a menos de 2 km de ilhas de ancoragem (anéis fechados
< 50 km).

- Primeira versão: o radar estava lido com a variável ELEVATION em vez de SURFACE. Depois de
  corrigido, a curva só passa no critério de validação em 0–5 km.
- Versão coerente: só pontos sobre gelo coerente. Em 0–5 km a calibração dá um viés de −90 m, e o
  erro RMS cai de 163 para 69 m (57 %) nos 2 voos de validação, o que passa no critério. Em 5–10 km
  a curva reprova.
- Erro estrutural restante: ±150 m (cerca de 30 % da espessura perto da linha).

Decisão do usuário: aplicar a correção corr(d) só em 0–5 km, nenhuma correção além disso, e
propagar ±150 m como incerteza estrutural. Todos os resultados são reportados com e sem a
correção.

## 6. Espessura hidrostática e linha composta

Script `montar_base_espessura.py`. Para cada segmento coerente:

    h_eq = fb − FAC(t) − corr(d)/K,    H = K·h_eq

- FAC: IMAU-FDM até 2023,98; depois, IMAU(2023,98) mais a anomalia do GEMB; mantida constante após
  2025,96, fim do GEMB. Sensibilidade com FAC só do GEMB.
- corr(d) aplicada em 0 ≤ d ≤ 5 km.
- d calculado à linha InSAR do ano; 2026 usa a linha de 2025.

Linha composta. A linha InSAR de alguns anos cobre pouco da caixa (2022: 55 km; 2024: 119 km,
contra 380–540 km em 2019–2021) e a de 2023 vem em milhares de fragmentos. Com a linha crua, d
erra por 38 a 72 km em 74–100 % da TEIS e por mais de 2 km em 64–67 % do tronco em 2022 e 2024.
A linha composta do ano a junta as partes de a e depois, em ordem de distância no tempo (a ± 1,
a ± 2, dentro de 2016–2025), as partes de outros anos a mais de 5 km da linha já montada. É
calculada em raster de 100 m.

Critério: fração da grade (|d| < 20 km) com |d_a − d_ref| > 10 km abaixo de 2 % em todo ano.
Resultado: passa no tronco em todos os anos (0,6–0,8 %); na TEIS fica em 1,7–3,4 %, com reprovação
leve em 2023–2025. O resíduo da TEIS tem o mesmo tamanho do da linha de 2025 sem composição
(3,2 %), que já cobre a TEIS inteira, e vem de diferenças reais entre as linhas. Cerca de 3 % das
células da TEIS em 2023–2025 podem cair na faixa de distância errada.

Consistência com a base anterior (2019–2023,99): todos os 2,68 milhões de segmentos coerentes da
base antiga estão na nova, com fb idêntico (mediana |Δfb| = 2·10⁻⁶ m). A base nova tem 3,53
milhões porque a antiga herdava um recorte sem razão física que cortava as faixas oeste e leste da
caixa. O critério de consistência ficou registrado como reprovado por essa causa.

## 7. Derretimento lagrangiano da língua

Script `estimar_derretimento_lingua.py`. Segue o método de Meng et al. (2025), adaptado à máscara coerente e à
espessura corrigida.

Advecção. Cada segmento coerente medido em t é levado para trás até a posição de origem em T_ref
por Runge-Kutta de 2ª ordem com a velocidade ITS_LIVE anual. Segmentos cuja origem cai na mesma
célula de 1 km (janela de 2 km) formam uma parcela.

Ajuste de Meng. Em cada célula de origem, h_eq é ajustado por um plano no espaço e linear no tempo,
com coeficiente temporal a6. DH/Dt = K·a6. Critérios de aceitação da célula: n ≥ 30 segmentos,
duração ≥ 2 anos, σ(a6) ≤ 0,5 m/a, corte de resíduos em 15 m e 3σ, quality = 0.

Divergência. ⟨H∇·v⟩ é a média, ao longo da trajetória e na posição real de cada medida, de
H = K·h_eq vezes a divergência do campo ITS_LIVE médio do período.

SMB. Média do período em cada célula, dividida por ρi.

Agregação. Faixas de distância pela d mediana da célula (0–5, 5–10, 10–20, ≥ 20 km na primeira
versão; faixas finas a partir das parcelas que cruzam a linha), separadas em tronco, língua e TEIS.

Incerteza. A unidade independente é a trilha. Jackknife por grupos de RGT (rgt mod 5, G = 5):

    σ_jk² = (G − 1)/G · Σ (θ_g − θ̄)²

Com G = 5, cada σ_jk tem 4 graus de liberdade (erro relativo de cerca de 35 %).

Regras de leitura:

- A correlação entre metades de RGT célula a célula é 0,37; só médias por faixa têm significado.
- Uma faixa é frágil quando −DH/Dt e −⟨H∇·v⟩ têm sinais opostos e ambos passam de 20 m/a; nesse
  caso a conclusão é rebaixada para indício.

Resultado da primeira versão (2019–2024, origem coerente em 2019, 564 mil segmentos de 23 RGT, 554
células na língua), com correção: 0–5 km 71 m/a (45 sem correção), 5–10 km 49, 10–20 km 35,
≥ 20 km 18, língua inteira 34, TEIS 5,8. A ordem de grandeza bate com Davis et al. (2023) e
Schmidt et al. (2023), cerca de 50 m/a perto da linha.

Limitação encontrada depois: essa versão não tinha nenhuma célula a menos de 2 km da linha e só 4
entre 2 e 3 km. A regra de origem coerente flutuante em 2019 exclui o gelo que cruza a linha durante
o período, e a 2–4 km/a esse gelo sai dos primeiros quilômetros em menos de um ano. A faixa 0–5 km
dessa versão representa na prática 3–5 km. As seções 9 e 10 tratam disso.

## 8. Origem por período

Script `estimar_derretimento_origem_periodo.py`. Pergunta: o derretimento mudou entre 2019,0–2021,5 e
2021,5–2024,0, quando a língua se desintegrou?

Desenho simétrico. Para cada período [t0, t1), os segmentos do período são advectados até t0. A
origem vale se a célula em t0 é coerente e montante nos dois ciclos mais próximos de t0 (ciclos 2–3
para 2019,0; 11–12 para 2021,5). ∇·v usa a velocidade do próprio período (2019–2021 e 2021–2022), e
a sensibilidade usa o campo comum 2019–2022. A comparação é por faixa, porque as células dos dois
períodos seguem gelo diferente. σ_Δ² = σ_jk,p1² + σ_jk,p2².

Critério de mudança detectada numa faixa: |Δ| > 2σ_Δ, mesmo sinal com e sem correção, e mesmo sinal
com a divergência do período e com o campo comum. 2σ_Δ é reportado como a menor diferença
detectável; acima de 20 m/a a faixa não tem poder para mudanças da ordem do sinal médio. A TEIS passa
pelo mesmo cálculo como controle.

Resultado: nenhuma faixa passa (maior |z| = 0,9 na língua, 1,5 na TEIS). O sinal de Δ troca com a
correção em 0–5 km e com o campo de velocidade em 10–20 km. A menor diferença detectável é 28 m/a na
língua inteira, 40 m/a em 0–5 km e 43–76 m/a nas demais faixas. Com este desenho, uma mudança de
cerca de 50 % do sinal médio não seria vista; o resultado indica falta de poder e não derretimento
constante.

Estes números usam a linha InSAR crua de 2022–2023 (seção 6) e foram substituídos pelos da seção 11.

## 9. Métodos alternativos

Script `comparar_metodos_derretimento.py`.

Curva m(d) = m∞ + A·exp(−d/L). Ajuste por mínimos quadrados nas células da língua, com σ por
jackknife. A curva vale se σ_L < L e o resíduo por faixa for menor que o σ da faixa. Resultado com
correção (462 células): m∞ = 15 ± 9, A = 84, L = 8,0 ± 3,3 km; média 0–5 km 77 ± 12 m/a, média
0–20 km 45 ± 4. O valor em d = 0 (98 ± 23) é extrapolação. Sem a correção a curva não passa
(L = 25 ± 30 km). Aplicada a p1 e p2, a curva também não detecta mudança.

Caixa euleriana. O derretimento do tronco pela caixa de balanço do projeto irmão (fluxo de porta,
R_M = 5 km, espessura medida pelo ICESat-2) dividido por ρi e pela área flutuante. Os dois métodos
compartilham só o ICESat-2. Na primeira comparação a caixa deu 137 ± 15 m/a no tronco, quase o dobro
do lagrangiano; a TEIS concordou (25 ± 3). A diferença no tronco foi resolvida na seção 12.

## 10. Parcelas que cruzam a linha

Script `cruzar_linha_aterramento.py`. Para medir os primeiros quilômetros depois da linha, a origem
em 2019,0 passa a aceitar gelo apoiado até 10 km a montante da linha de 2019, além do gelo coerente
flutuante. Entram só os segmentos flutuantes no momento da medida (d ≥ 0 à linha do ano), coerentes,
e o ajuste da parcela usa só as observações depois da travessia.

- Duração mínima do ajuste: 2 anos (principal) e 1 ano (sensibilidade). A resolução lagrangiana perto
  da linha é da ordem de v·T, 4–6 km para 2 anos a 2–3 km/a.
- Faixas finas: 0–1, 1–2, 2–3, 3–5, 5–8, 8–12 e 12–20 km.
- Faixa medida: ≥ 10 células e σ_jk < 50 % do valor.
- Toda faixa abaixo de 3 km é condicional, porque ali o gelo ainda flexiona com a maré e a
  hidrostática é uma suposição.

Resultado (701 mil segmentos, 47 % de parcelas apoiadas em 2019), tronco com/sem correção: 0–1 km
81/87, 1–2 km 72/82, 2–3 km 63/66, 3–5 km 77/56, 5–8 km 69/44, 8–12 km 48/42, 12–20 km 33/32 m/a.
Média 0–5 km ponderada por km: 74 ± 7 (69 ± 9 sem correção). TEIS 0–5 km: 23 ± 5 e 19 ± 5. Abaixo
de 3 km os valores com e sem correção concordam. Durações de 1 e 2 anos dão o mesmo resultado
(duração mediana do ajuste 3,3–4,6 anos). O máximo fica junto à linha e a escala de decaimento é de
8 a 10 km.

## 11. Derretimento por período 2019–2026 e mudança detectável

Script `estimar_derretimento_por_periodo.py`. A fase 3 revisou as exclusões herdadas sem afrouxar limiares: removeu
cortes sem justificativa física, acrescentou dado e redesenhou testes mal escritos, sempre com o
critério novo registrado antes de rodar.

Exclusões removidas: o corte em t < 2024,0 (33 % dos ciclos), a velocidade limitada a 2019–2022, as
forçantes que acabavam em 2023, a regra de origem que deixava de fora o gelo a mais de 10 km da
linha e o recorte oeste/leste da caixa. Mantidos: quality = 0 e os critérios de aceitação do ajuste
de Meng.

Desenho:

- Períodos p1 [2019,0; 2021,5), p2 [2021,5; 2024,0), p3 [2024,0; 2026,72]; p12 [2019,0; 2024,0]
  para comparar com a seção 10; total [2019,0; 2026,72].
- Origem no início do período: gelo apoiado até 30 km a montante da linha do ano, ou célula coerente
  ligada ao gelo apoiado. A regra sem frente (componentes 8-conexas da união de células coerentes e
  apoiadas) concordou com a regra IceLines em 70,6 % das células de 2019, abaixo dos 90 % exigidos;
  por isso usa-se a regra IceLines onde a máscara cobre (até 2023,99) e a regra sem frente só nas
  faixas oeste e leste. Em 2024,0 a janela de ciclos para a origem tem metade do tamanho, e p3 é
  declarado.
- Advecção com ITS_LIVE 2019–2025 (o deslocamento das posições de 2019 em relação à velocidade
  2019–2022 tem mediana 4 m e p95 117 m).
- Divergência média dos anos do período (p1 2019–21, p2 2021–23, p3 2024–25); sensibilidade com a
  divergência fixa 2019–2025.
- σ_Δ por jackknife da diferença pareada (mesmos grupos de RGT nos dois períodos).

Critério de mudança: |Δ| > 2σ_Δ, mesmo sinal com e sem correção e com a divergência fixa.

Resultados no tronco 0–5 km (com/sem correção): total 2019–2026,7 84 ± 8 / 78 ± 4; p12 73 ± 11 /
70 ± 10, igual à seção 10, o que mostra que a linha composta e o fim do recorte não mudaram o número
do tronco. Por período: p1 74 ± 17, p2 54 ± 17, p3 68 ± 14 (com correção).

Mudanças detectadas:

- Tronco 8–20 km, p3 − p2 = −32 ± 10 m/a (z = −3,3); também p3 − p1 = −19 ± 9. A queda vem do termo
  lagrangiano (−K·a6 cai de 76–85 para 32 m/a) com a espessura mediana caindo de 524 para 421 m.
- TEIS, p2 − p1: 0–20 km −6 ± 2 (z = −2,6); 3–8 km −17 ± 5. Sem recuperação em p3.
- Tronco 0–1 km: queda e volta (−66 ± 19 e +70 ± 27) que passa no critério mas não é interpretada:
  fica só numa faixa de 1 km dentro da zona de flexão, a faixa vizinha não acompanha, e a forma
  sugere artefato de origem ou de linha em 2021,5.

Não detectado: tronco 0–5 km e 0–20 km em qualquer par. Limite de detecção no tronco 0–20 km:
35 (p2−p1), 18 (p3−p2) e 19 (p3−p1) m/a; em 0–5 km: 47, 19 e 33; na TEIS 0–20 km: 5–9 m/a.

p3 condicional à FAC: cortando p3 em 2025,96, fim do GEMB, o tronco 0–5 km cai de 68 ± 14 para
28 ± 10. O teste não separa o efeito da FAC mantida constante do efeito da janela mais curta (40 %
menos células). A queda a 8–20 km aparece também na versão cortada.

## 12. Caixa euleriana e sub-caixas

Script `dividir_caixa_fluxo.py`. Reaproveita a caixa de balanço `28b_caixa_aterramento` do projeto
irmão (alturas, γ, fluxos, H da porta, calibração K_S1) com variáveis de ambiente
`CAIXA_PORTA_MEDIDA=1` e `CAIXA_NBOOT=50`. σ por bootstrap de RGT com 50 réplicas.

Teste de área. A caixa usa d à união rasterizada (500 m) das linhas 2019–2025. Essa união cobre
404 km² com d exatamente 0 no tronco (336 km² só pelos fragmentos de 2023). Essas células entravam
no M_b e ficavam fora da área usada para converter Gt/a em m/a. A área flutuante pela linha composta
de cada ano é 571–665 km² (média 604 km², fator 1,59).

Teste das sub-caixas:

| sub-caixa | área | M_b (Gt/a) |
|---|---|---|
| apoiada, −10 a −3 km | 763 km² | 0,7 ± 4,0 |
| junto à linha, −3 a +5 km | 1.164 km² | 33,0 ± 5,5 |
| tronco inteiro | 1.927 km² | 35,4 ± 5,3 |

A parte apoiada fecha em zero, então a porta de terra, o H do BedMachine, o ITS_LIVE e o dM/dt
euleriano não criam desequilíbrio. Com a área corrigida, o tronco 0–5 km dá 86 ± 10 m/a com a porta
de mar medida pelo ICESat-2 (47,6 Gt/a) e 64 ± 10 m/a com a porta do BedMachine (35,4 Gt/a). Os dois
cenários concordam com o lagrangiano (74 ± 7, 73 ± 11 e 84 ± 8). O derretimento do tronco nos
primeiros 5 km fica em 64–87 m/a por dois métodos independentes.

Consequência para o projeto irmão: os totais em Gt/a não mudam, mas o rótulo R_M = 5 km mede a
partir da borda externa de uma faixa de linhas de cerca de 400 km², e qualquer conversão para m/a
precisa da área flutuante do ano.

## 13. Números de referência

| grandeza | valor | origem |
|---|---|---|
| tronco 0–5 km, 2019–2024 | 74 ± 7 m/a (69 ± 9 sem correção) | `cruzar_linha_aterramento.py` |
| tronco 0–5 km, 2019,0–2026,7 | 84 ± 8 / 78 ± 4 m/a | `estimar_derretimento_por_periodo.py` |
| tronco 0–5 km, caixa | 86 ± 10 (porta medida) / 64 ± 10 (BedMachine) m/a | `dividir_caixa_fluxo.py` |
| TEIS 0–20 km, 2019–2026,7 | 10 ± 3 m/a | `estimar_derretimento_por_periodo.py` |
| mudança tronco 8–20 km, p3 − p2 | −32 ± 10 m/a | `estimar_derretimento_por_periodo.py` |
| mudança TEIS 0–20 km, p2 − p1 | −6 ± 2 m/a | `estimar_derretimento_por_periodo.py` |
| escala de decaimento com d | 8–10 km | `comparar_metodos_derretimento.py`, `cruzar_linha_aterramento.py` |
| erro estrutural da hidrostática | ±150 m | `avaliar_erro_hidrostatico_coerente.py` |

## 14. Reprodução

Ambiente em `environment.yml` (instala o pacote `derretimento_basal` com `pip install -e .`). Os
caminhos são lidos por `src/derretimento_basal/caminhos.py` a partir de `config/caminhos.yaml`
(copiar de `config/caminhos.example.yaml`) ou das variáveis LINGUA_DATA, PROJECT_DIR e WORKSPACE_DIR:

- `lingua_data`: dados intermediários deste fluxo (células, base ATL06, segmentos, caches);
- `project_dir`: projeto irmão de escala de bacia (extratos ATL06, MEaSUREs, firn GEMB, geometria da
  caixa), lido só por dados; o código que vinha dele está copiado em `src/derretimento_basal/`;
- `workspace_dir`: dados compartilhados (frentes, linhas InSAR, MCoRDS, modelo de maré).

A ordem de execução e as dependências estão no `Snakefile` (`snakemake -c1` para a cadeia,
`snakemake -c1 analises` e `snakemake -c1 figuras` para o resto); os parâmetros, em
`config/<pasta>.yaml`. Cada script também roda sozinho a partir da raiz do repositório. As tabelas de
saída ficam em `outputs/tables/` e as figuras em `outputs/figures/`; os cadernos `notebooks/00` a
`07` explicam cada passo com os mesmos números.

## 15. Pendências

1. Feito: os scripts foram renomeados e reorganizados no modelo do irmão (2026-12-15; ver
   `docs/MAPA_ETAPAS.md`). As tabelas de `outputs/tables/` mantêm o identificador no nome
   (`L5_faixas.csv`…) de propósito, porque o pré-registro e os cadernos as citam assim.
2. O preregistro cita os nomes antigos de arquivo e de pasta (`pipeline/`, `outputs/`); acrescentar
   uma nota no topo ou deixar só a correspondência pelo índice.
3. O critério 3 da primeira versão do derretimento foi registrado como mal escrito; a versão por
   período o substituiu, e o texto do preregistro deve dizer isso de forma explícita.
4. Os resultados das seções 8 a 10 usam a linha InSAR crua de 2022–2023; o texto e os cadernos
   devem indicar que o número final do tronco é o da seção 11, e que p12 mostra que o erro não
   alterou o tronco.
5. p3 condicional à FAC mantida após 2025,96 e à velocidade de 2025 só do ITS_LIVE; refazer quando
   o GEMB for estendido.
6. Faixa 0–1 km: mudança que passa no critério e não é interpretada; manter a nota em todos os
   lugares onde a tabela aparecer.
7. A hidrostática na zona de flexão (d < 3 km) continua sendo suposição; o único teste é a
   concordância com e sem correção.
8. Cerca de 3 % das células da TEIS em 2023–2025 podem ter faixa de distância errada (linha
   composta).
9. Os dados das figuras foram exportados de forma interativa; falta um script que os gere.
10. Radar USAP-DC 601860 avaliado e não baixado; não é necessário enquanto caixa e lagrangiano
    concordarem.
