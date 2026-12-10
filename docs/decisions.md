> Copy of the shared decision log of the Thwaites project (same file as in
> `thwaites-melange-crevasses/docs/decisions.md`, state of 2026-12-10).

# Registro de decisões — THWAITES-PROJECT

Cada entrada: o que foi decidido, por quem, e a evidência. Nada aqui é herdado do artigo de 2026.

## 2026-12-04 — aprovadas pelo usuário ("faça o que achar melhor" sobre o plano)

### D1. Domínio
- Núcleo = bacias **Thwaites (186.757 km²) + Haynes (9.586 km²)** do MEaSUREs Antarctic
  Boundaries v2 (NSIDC-0709), tipo GR. Total 196.343 km².
- Domínio de processamento = núcleo + 20 km, ∩ gelo apoiado (união das bacias GR):
  237.840 km². A faixa toca Pine Island (14.943 km²), Bindschadler (9.445), Kamb (4.885),
  Pope (4.802), Getz (4.193) e outras menores; serve só de apoio à interpolação.
- Balanço de massa integrado **por bacia** (Thwaites e Haynes separadas) sobre o núcleo.
- Corte junto à linha de aterramento: por ponto, com linhas 2018+ (fase 2), não pelo polígono
  MEaSUREs (linhas antigas).
- Arquivo: `data/auxiliares/dominio.gpkg` (camadas bacias_nucleo, nucleo, dominio,
  faixa_vizinhas, busca_lonlat). Código: `src/thwaites_dyn/dominio.py`.

### D2. Produto e período
ATL06 r007, de 2018-10-14 ao último grânulo publicado (consulta CMR de 2026-12-04: set/2026).
11.548 grânulos tocam o domínio (724,7 GB inteiros). Mai–jun/2024 têm ~25 % dos grânulos de um
mês normal no próprio CMR (lacuna da missão).

### D3. Aquisição (desvio declarado da regra "um grânulo por vez" do CLAUDE.md)
Benchmark em 30 grânulos (logs/aquisicao_manifesto.jsonl):
| modo | vazão |
|---|---|
| 1 processo | 5,6 MB/s |
| 4 processos | 8,4 MB/s |
| 6 processos | 7,9 MB/s |
A rede satura em ~8 MB/s; só 1–70 % de cada grânulo cai no domínio (grânulos de ~130 MB:
1–7 %). Solução híbrida:
- grânulos > 30 MB (8.560): **NASA Harmony trajectory-subsetter** (recorte por forma e
  variáveis no servidor). Conferido em 3 grânulos: mesmos pontos e Δ = 0,0 em h_li, x, y,
  delta_time, dh_fit_dy, quality e forte em relação à extração do grânulo inteiro, depois de
  mandar ao servidor o domínio + 15 km densificado (com a forma exata ele perdia 0,3–3,5 % na
  borda);
- grânulos ≤ 30 MB (2.988): download direto, 3 processos.
Estimativa: ~200 GB e ~7 h, contra 725 GB e ~25 h. A regra que importa (nenhum .h5 fica em
disco) continua: cada arquivo é apagado em `finally` logo após a extração; pico em disco de
poucos arquivos. Autenticação por `~/.netrc` (sem senha digitada; roda desassistido).
SlideRule (`atl06x`) descartado por ora: a versão 5.x exige autorização via conta GitHub, que
é decisão do usuário.

### D4. Contrato dos dados (v3, `src/thwaites_dyn/extrator.py`)
Novo em relação ao v2: dh_fit_dy, forte/fraco (orbit_info/sc_orient), fpb_warning_flag,
signal_selection_source, layer_flag, r_eff, h_rms_misfit, bsnow_h, dem_flag, seg_azimuth.
Removido: lon/lat (recalculáveis), sigma_geo_at/xt (constantes 5 m), tide_earth/load/pole (já em
h_li). QC não aplicado na extração. ~96 bytes/ponto; estimativa total ~41 GB.

### D6. QC escolhido pelo erro em repetição de trilha (preliminar: 6 RGT, 2,5 M segmentos)
Medida: |resíduo| de cada segmento contra o ajuste robusto de repetição de trilha (mesma
superfície vista por outros ciclos e pelo outro feixe). Base sem filtro: blunder (|r|>0,5 m) 1,77 %.
| combinação | mantém | blunder > 0,5 m | p99 |r| |
|---|---|---|---|
| quality=0 | 96,3 % | 0,87 % | 0,43 m |
| + sig_sel_source=0 + h_li_sigma<0,2 + h_robust_sprd<0,5 (**G, adotada**) | 92,5 % | 0,20 % | 0,20 m |
| QC do projeto pai (quality0, sprd<1, msw≤4, dem<100) | 94,1 % | 0,58 % | 0,34 m |
| G + cloud_flg_asr<5 | 59,2 % | 0,29 % | 0,18 m |
Nuvem, layer_flag e neve soprada pioram pouco o erro (blunder 2–4 %) e custariam 40–70 % do dado:
não entram (o ajuste robusto absorve o resto). |h_li − dem_h| não acrescenta nada depois de G.
A reavaliar com o conjunto completo (etapa 03 rodada em todas as RGT).

Achado: no ciclo 4 (jul–set/2019) a RGT 310 foi apontada ~2 km fora da trilha de referência; os
ciclos 1–2 também não têm apontamento de repetição. Esses ciclos não entram no método de repetição
de trilha (|dy| ≤ 150 m) e serão cobertos por cruzamentos.

### D5. Firn/SMB após 2025
GEMB v1.5 (ERA5) vai até 2025. 2026 entra como mudança de altura com incerteza declarada para a
conversão em massa (ou o balanço de massa fecha em dez/2025), a decidir quando houver os números.

## D7 — GIA (2026-12-05)
- Campo adotado: Willen et al. 2025 (TC 19:2213; doi:10.5281/zenodo.15115164, CC-BY-4.0),
  20 km, EPSG:3031 (conferido: coordenadas batem com pyproj 4326→3031 em < 60 m).
  Soerguimento médio na área de integração: Thwaites 11,2 mm/a (p5–p95 1,8–33,4; σ médio
  5,2), Haynes 33,1 mm/a (σ 6,2). Efeito na massa da Thwaites ≈ −1,9 km³/a ≈ −1,7 Gt/a.
- Alternativa estrutural: Caron 2018 (≈ 2 mm/a, manto viscoso) — reportada como sensibilidade.
- **Circularidade**: Willen deriva o GIA do resíduo GRACE − (CryoSat-2 + firn) até ~2021.
  Usá-lo na altimetria E no GRACE torna o fechamento altimetria × GRACE parcialmente
  dependente. No fechamento: apresentar também o GRACE com ICE6G-D (JPL) e discutir; não
  vender a concordância como validação independente do GIA.
- σ do GIA tratado como totalmente correlacionado na bacia (conservador).

## D8 — GRACE/GRACE-FO: vazamento (2026-12-05)
- JPL RL06.3 v04 CRI, soma ponderada por fração de célula 0,5° dentro do domínio de
  integração (mesma área da altimetria). Thwaites, 2018,75–2026,7: **bruto −35,9 ± 1,6 Gt/a**
  (σ com AR(1) do resíduo; GIA = ICE6G-D do JPL).
- Fator de vazamento por modelagem direta com ρ_gelo·dh/dt do ATL15 r005 A3 (2019–2026):
  - massa do mascon espalhada no mascon inteiro (com oceano): k = 1,63 → −58 Gt/a;
  - só na parte de terra (land_mask, coerente com o CRI): **k = 1,34 → −47,9 Gt/a**;
  - Haynes: k = 0,84 (recebe vazamento da Thwaites/Smith, em vez de perder).
- O k depende da hipótese de emulação (o mascon recuperaria a média do seu interior; ignora
  a regularização do JPL). **Incerteza estrutural**: reportar faixa bruto ↔ corrigido
  (−36 a −48 Gt/a) e não um σ formal. Melhorar: emulação com a matriz de sensibilidade/
  regularização do JPL, ou comparar com os mascons GSFC.

## D9 — Ensaio ponta a ponta 04→11 (84 RGT, ~6 %; 2026-12-05)
Rodado em pasta de rascunho antes da cadeia completa, para achar erro antes de gastar horas.
- **Bug corrigido (grave)**: ajuste por ponto em MQO puro era arrastado por um único ciclo
  espúrio (ex.: −67 m sustentado por 1 segmento): todos os resíduos inflavam (±10 m), a
  rejeição por MAD não separava o ponto (mascaramento) e saíam taxas de −53/+44 m/a.
  Correção em src/thwaites_dyn/serie_ponto.py: (1) descartar alturas de ciclo com < 3 segmentos na janela
  (3,9 % das linhas); (2) partida robusta por IRLS-L1 antes da rejeição por MAD; β final por
  MQO nas linhas ativas. Depois: min/max de b −6,4/+16 m/a; 5,7 % das linhas rejeitadas.
- **Interpolação (CV retendo RGT inteiras, 4 dobras)**: RMSE OK 0,102; RK(logv, d_GL) 0,102;
  IDW 0,108; KED 0,12–0,14 (coeficientes locais instáveis com 32 vizinhos); OK normalizada
  (efeito proporcional) 0,16 → descartada. **A integral da bacia é insensível ao método**
  (OK −46,15 × RK −46,45 km³/a, 0,6 %).
- **Variância de krigagem otimista**: z_std 4–5 global, 8–12 no tronco (v ≥ 100 m/a), 1–2 no
  interior lento. O σ da massa usa calibração empírica por classe de velocidade.
- **IOM**: descarga pelo mar 111→116 Gt/a (2018→2025). Fluxo pelas divisórias: litoral
  estável ≈ 6 Gt/a (troca real; entra) e interior 0–10 Gt/a oscilante (ruído; vai ao σ).
- **Fechamento (ensaio, Thwaites, 2019–2025)**: altimetria −48,7 ± 2,7; GRACE bruto −38,6,
  corrigido −51,5; **IOM −24 ± 15** — o IOM destoa ~25 Gt/a e quase não depende do
  subconjunto. Suspeitos: SMB do GEMB-ERA5 alto (média 90 Gt/a) e/ou espessura do BedMachine
  na linha. A investigar na rodada completa (comparar com outro SMB e com espessura de
  radar onde houver).

## D10 — Desligamento do PC durante a aquisição (2026-12-05)
- 1 linha do manifesto truncada (removida; leitor agora tolera), 129 parquets íntegros sem
  linha no manifesto (lidos por inteiro e registrados como recuperados), 2 parquets com
  rodapé corrompido (apagados e refeitos). 2 .h5 parciais apagados. Conferência final em
  scripts/01_aquisicao/01c_verificar_aquisicao.py.

## D11 — Rodada completa, lacuna do IOM e validação ATL15 (2026-12-05)
- **Cadeia completa 04→11 + 03** sem erro (logs/cadeia_completa.log). CV escolheu KED(logv):
  RMSE 0,0627 m/a, empatado com RK 0,0628 e IDW 0,0633 (OK 0,0683); o desempate real é a
  calibração (z_std 2,0 contra 3,8–4,1). Thwaites dV/dt −42,5 km³/a; Haynes −6,0.
- **Fechamento Thwaites 2019–2025 (Gt/a)**: altimetria −48,0 ± 2,1; GRACE corrigido −51,5 ±
  2,3 (bruto −38,6); IOM −31,4 ± 15,2. Haynes (9.500 km² < 1 mascon): GRACE só indicativo.
- **Lacuna do IOM (~17 Gt/a) não é o SMB**: GSFC-FDM v1.2.1 (MERRA-2; ../data/smb_thwaites.nc)
  integrado no mesmo domínio dá 101,2 / 98,4 / 73,1 Gt em 2019/20/21 contra GEMB 105,6 / 101,0 /
  73,6 (≤ 4 %). Dois modelos com reanálises diferentes concordam → SMB não explica.
- O termo dominante do σ_IOM é o erro de espessura correlacionado na linha (errbed: ~11 Gt/a,
  10 % de D). A lacuna é 1,1σ → **não significativa**; fecharia com espessura ~15 % menor na
  porta. Teste possível: espessura de radar (MCoRDS/OIB) cruzando a porta; não feito.
- **Validação externa ATL15 r005 (A3, 1 km, 2019,0–2026,0)** — scripts/02_altimetria_icesat2/12_validacao_atl15.py:
  célula a célula r = 0,97, viés −0,003 m/a, MAD 0,014 m/a; tronco (v ≥ 100) dp 0,25 m/a.
  Integral Thwaites −42,48 (nosso) × −42,09 km³/a (ATL15): 0,9 %. Mesmas medidas ATL06 →
  valida a interpolação/agregação, não a medida.

## D12 — Figuras (R, earthsci-figures; 2026-12-05)
- Dados exportados por scripts/06_dados_figuras/13_dados_figuras.py (R sem ncdf4/terra/arrow aqui → CSV/GPKG);
  tudo regenerável por figuras/rodar_figuras.sh. Saídas .svg/.pdf/_preview.png + *_source.csv.
- σ do mapa (Fig. 2b): fator de calibração da CV interpolado em log10(v) entre os centros das
  classes (a versão por classe criava degraus artificiais no mapa).
- Fig. 2c / Fig. 3b: a taxa em altura do tronco da Thwaites é MENOS negativa em 2022,75–2026,7
  que em 2019–2022,75 (volume −39,8 → −32,9 km³/a). Não interpretar como desaceleração dinâmica
  sem antes separar SMB/firn: 2019–2020 tiveram SMB alto (+ altura no início da 1ª metade).
- Hovmöller (Fig. 3a): afinamento > 2,5 m desde 2019 já alcança ~150 km da linha em 2026.

## D13 — Mapas polidos e variáveis novas (2026-12-05)
- scripts/06_dados_figuras/14_dados_mapas.py + figuras/lib/mapas_base.R, mapas_grandes.R (M1–M3), mapas_novos.R (M4–M9):
  relevo REMA 480 m sombreado (exagero 3×), graticule, contornos ITS_LIVE 100/500/1500 m/a.
- Massa por célula (M4): ρ_i(dh/dt − dFAC/dt − U_GIA) no mesmo ajuste linear+anual, 2019,0–2025,96
  (fim do GEMB). Integral ≈ −53,5 Gt/a — só verificação; o número oficial é o da etapa 11
  (janela e método diferentes).
- **Aceleração em massa (M5)**: o tronco perde MENOS em 2022,75–2025,96 que em 2019–2022,75
  (+0,2 a +0,4 m e.a./a na faixa de ~50 km da linha) mesmo com o firn do GEMB descontado → o
  padrão de M3 não é efeito de firn no GEMB de 10 km. Ainda não testado: variabilidade de
  acumulação local abaixo de 10 km e contaminação pelos lagos (manchas ±0,4 isoladas = lagos).
- Ciclo anual (M6): máximo de altura em ago–out em quase toda a bacia; amplitude ≥ 0,4 m no
  tronco é aliasing de afinamento não linear, não sazonalidade.
- Lagos (M8): RMS do resíduo > 0,5 m isola ~4 feições compactas no centro do tronco (aglomerado
  de lagos ativos da Thwaites) e várias menores; a mancha extensa junto à linha é dinâmica não
  linear, não lago. É diagnóstico, não inventário.
- Velocidade (M7b): mudança 2025 × 2018 só onde v > 50 m/a; fora do tronco é ruído do ITS_LIVE.

## D14 — Bolsos de dh/dt positivo (2026-12-05)
scripts/05_lagos_subglaciais/15_bolsos_positivos.py; Fig. 7 (figuras/exploratorias/fig7_bolsos.R) e M10 (figuras/exploratorias/mapa_atl15.R).
- Detecção: dh/dt − mediana móvel 31 km > 0,10 m/a e dh/dt > 0, ≥ 8 km². 14 bolsos (P1–P14).
  Mesma detecção no ATL15: 13/14 reaparecem (sobreposição 22–100 %); 4 bolsos pequenos só no
  ATL15 (9–29 km²). P8 (9 km², 19 km da linha) não tem nenhum ponto bruto e o ATL15 dá −0,09 →
  artefato de interpolação perto da linha.
- Pontos brutos (sem krigagem) dentro × anel de 5–15 km: em todos os 13 bolsos com dado a taxa
  bruta é positiva e maior que a do anel → os bolsos são reais, não produto da krigagem.
- Séries (bolso − anel; ICESat-2 bruto e ATL15 concordam ponto a ponto):
  · P12 (86 km², ~128 km da linha, 106,1°W 76,6°S): sobe ~6,5 m de 2019 a 2023,6, depois desce
    devagar (~−0,5 m/a). P13 (87 km², ~157 km): enche 2019–2021,5 (+3 m), ESVAZIA em
    2021,5–2021,75 (−2 m), reenche 2022–2025,2 (+4,5 m) e ESVAZIA de novo em 2025,25–2025,56
    (−2,7 m). P12 dá um salto de +1,3 m exatamente em 2021,6–2021,8 → hipótese de drenagem
    P13 → P12 (como Thw142/170 → Thw124 em 2017, Hoffman 2020); volumes só batem em parte.
  · P10 (52 km², 149 km, v 134 m/a): enchimento acelerado desde 2024,5 (+2 m em 1,5 a).
  · P7 (345 km², Haynes, 100 km) e P6 (149 km², 204 km): subida contínua ~0,3 m/a.
- Identificação com lagos publicados NÃO feita: as distâncias aqui são euclidianas ao
  flutuante, e os nomes Thw124/142/170 usam distância ao longo do fluxo; falta o contorno
  oficial (Smith 2017 / Livingstone 2022). Hoffman 2020 e Arthur 2025 não trazem eventos
  2019–2026 da Thwaites; um artigo CEE 2026 (s43247-026-03502-2, não lido: acesso negado) relata
  drenagem de Thw124 2019–início de 2025 (2,26 km³) — CONFLITA com P12 enchendo se P12 = Thw124.
- **Identificação (2026-12-05, etapa 16):** base de Livingstone et al. 2022 (ORDA, doi
  10.15131/shef.data.18094037.v1; só pontos centrais + área/volume, sem contorno) em
  data/externo/livingstone2022/. P12 = THW142 (2,1 km), P13 = THW170 (3,8 km). Os demais bolsos não
  casam com lago publicado (P6 a 12 km do WT, sem sinal no ATL15 em WT: provavelmente não é o WT).
  Séries lago − anel (círculo de área publicada; ATL15 e pontos brutos), cascata:
  THW170 enche 2019–2021,0 (+2,3 m), drena 2021,5–2021,75 (−1,0 m) → THW142 +0,9 m no mesmo
  trimestre → THW124 +1,0 m no seguinte (2022,0). THW170 reenche 2022–2025,25 (+2,9 m), drena em
  2025,25–2025,5 (−1,5 m) → THW124 +0,8 m (THW142 sem resposta clara). Entre eventos o THW124 desce
  ~0,4 m/a (drenagem lenta) — compatível com a "drenagem 2019–2025" do artigo CEE 2026, que portanto
  NÃO conflita: P12 não é o THW124. THW70 sobe +0,7 m em 2023,25–2023,75, sem doador identificado.
  Limites: círculo ≠ contorno (THW124 tem 39 × 16 km) → amplitudes diluídas e volumes só ordem de
  grandeza; os pontos brutos dão amplitude menor que o ATL15 no THW124/THW70 (cobertura de trilhas).
  Fig. 8 (figuras/exploratorias/fig8_cascata_lagos.R).
- **Contornos pelo sinal e volumes (2026-12-05, etapa 17):** contorno = componente conexa de
  A = Δh − mediana móvel 41 km com s·A > 3σ (σ = MAD do mapa, 0,10–0,13 m) tocando o disco do lago;
  V = ΣA·1 km². Duas fontes (cubo deste estudo × ATL15) e k = 2/3/4. V (km³, k = 3, cubo / ATL15):
  · Drenagem 1 (2021,35→2022,09): THW170 −0,29 / −0,46; THW142 +0,05 / +0,08; THW124 +0,35 / +0,60.
  · Drenagem 2 (2025,30→2025,83): THW170 −0,28 / −0,61; THW142 +0,01 / 0,00; THW124 +0,45 / +0,74.
  · Enchimentos: THW142 2019–2023,4 +0,78 / +1,07; THW170 2022–2025,2 +0,64 / +0,74; THW70 2023 +0,26 / +0,33.
  Os receptores ganham 1,2–1,6× o que o THW170 perde, nas duas fontes → balanço não fecha:
  entrada adicional (montante não visto), contorno do doador incompleto (o THW170 continua
  recebendo água durante o evento) ou resposta não hidrostática; em aberto. O cubo dá ~40–60 % do
  volume do ATL15 (suavização temporal/espacial diferente) — diferença estrutural, muito maior que
  o ruído (σ·√N ≈ 0,002 km³, otimista) e que a sensibilidade a k (≤ 10 %).
- **Lago não catalogado L108W (108,3°W 76,0°S; ~70 km da linha; v ≈ 660 m/a):** visto no mapa da
  drenagem 2; pontos brutos (lago 4 km − anel 10–20 km) estáveis em ±0,3 m de 2019 a 2025,50 e
  −3,5 m em 2025,84, −4,1 em 2026,34, −3,3 em 2026,59 (n = 113–274 pontos/ciclo). ATL15 −2,3 m em
  2025,75 e −3,7 em 2026,0. V = −0,21 (cubo) / −0,49 (ATL15) km³, área 210–400 km².
  Não está em Livingstone 2022; não foi feita busca bibliográfica específica. Destino da água não
  identificado. Mancha positiva a oeste dele no mapa da drenagem 2, não investigada.
- **Busca bibliográfica sobre o L108W (2026-12-05):** lidos o texto principal de Wilson et al. 2025
  (Nat Commun 16:8311, CryoSat-2 2010–2020; 85 lagos novos, só 12 na Antártica Ocidental; nomes no
  texto não incluem Thwaites; contornos em zenodo 10.5281/zenodo.16330564, zip 560 kB, não baixado),
  Gourmelen et al. 2025 (Nat Commun 16:2272; 7 lagos ligados a 44–408 km da linha, drenagem de 2013
  de 7,22 ± 0,26 km³; 2017: THW170+THW142 → THW124; dados até 2021; posições só em figura) e
  Zeising et al. 2026 (CEE 7:366; THW124 ≈ 257 km², −8,8 m 2019–início de 2025 = 2,26 km³; série
  ICESat-2 até o inverno de 2025). Kim et al. 2025 (JGR-ES, 27 lagos CryoSat-2 2010–2022) inacessível
  (403); contornos em KPDC doi 10.22663/KOPRI-KPDC-00002459 (.nc 88 kB, não baixado).
  Resultado: nenhum texto acessível descreve lago em 108,3°W 76,0°S nem drenagem em 2025,5–2026;
  NÃO dá para afirmar que é inédito sem cruzar com os contornos de Kim 2025, Wilson 2025 e
  Gourmelen 2025 (Fig. S1). Ponto crítico: os −8,8 m do THW124 de Zeising são altura absoluta;
  aqui o dh/dt absoluto no THW124 é −1,4 m/a e o relativo ao anel só −0,15 a −0,4 m/a → se Zeising
  não tirou o afinamento dinâmico do tronco, os 2,26 km³ superestimam a drenagem (não verificado:
  só li trechos do texto, não os Métodos inteiros).
  VERIFICADO depois (Métodos de Zeising 2026): o contorno do THW124 é "subsidência > 2,5 m entre
  2022 e 2024" sobre altura absoluta, sem remover afinamento regional. ATL15, círculo de 257 km²
  no ponto do THW124, 2019,0→2025,0: lago −6,2 m, anel 5–15 km −4,0 m, lago − anel −2,3 m
  (≈ 0,6 km³ contra 2,26 km³ publicados). Uns 2/3 da "drenagem" publicada parecem ser afinamento
  dinâmico do tronco; o contorno por limiar absoluto também seleciona a área de maior afinamento.
  Ressalva: círculo ≠ contorno deles, e o anel também está no tronco rápido.

## D15 — Uma trilha no tempo: RGT 127 (2026-12-05)
scripts/05_lagos_subglaciais/18_perfil_rgt.py (--rgt N) e figuras/exploratorias/fig9_rgt127.R. Escolha: entre as RGTs que cruzam a caixa
da cascata, a 127 é a única que passa pelos três lagos THW170, THW142 e THW124 com ≥ 15 ciclos em
cada (27 ciclos no total; também cruza THW70). A RGT 249 é a melhor para o lago L108W (21 ciclos).
Só pontos de 60 m aceitos pelo ajuste por ponto, sem interpolação; ciclo anual ajustado removido.
- Hovmöller de 1 km: dh acumulado desde 2020,01 (1º ciclo com ≥ 90 % de cobertura) e dh/dt em
  janela móvel de 1 ano (≥ 3 ciclos, ≥ 0,45 a de extensão).
- Lago − anel local da própria trilha (5–15 km da borda do lago). Uma referência longa (170 km de
  tronco) foi testada e descartada: a mediana mudava conforme a parte da trilha coberta em cada ciclo.
- Leitura: THW142 sobe ~2,4 m entre 2021,50 e 2021,75 e cai ~1,7 m no ciclo seguinte (o mesmo
  transitório do ATL15), depois enche até ~4 m acima do anel em 2024; o trecho do THW170 tem
  dh/dt móvel de −1,3 m/a em 2021 e +0,5 m/a em 2023 (drena, depois reenche; a trilha corta o lobo
  oeste do contorno, não o centro do lago). Tronco a jusante: −1 a −3 m/a.
- Limites: só ~13 dos 27 ciclos cobrem a trilha inteira com pontos dos dois lados do lago; não há
  ciclo completo entre 2024,73 e 2025,73, então a drenagem de 2025 NÃO é resolvida por esta trilha.
  Na janela móvel, centros vizinhos que usam o mesmo conjunto de ciclos dão o mesmo valor (patamares
  em e). THW124 tem série ruidosa (±0,8 m) nesta trilha.

## D16 — dh/dt da bacia inteira ano a ano (2026-12-05)
- Pedido: série temporal de dh/dt de toda a Thwaites (não uma trilha). Etapa 19 + Fig. 10.
- Método: taxa em janelas anuais INDEPENDENTES (Y ≤ t < Y+1, 4 ciclos; 2026 = jan–set), MQO de
  dh sem ciclo anual (s, q do cubo; no ATL15 ajustados por célula na série inteira). Janelas
  móveis foram descartadas: compartilham ciclos e criam patamares (visto na D15).
- Integral da Thwaites por zona de distância ao gelo flutuante (0–50, 50–150, ≥150 km); massa =
  dM_Gt da etapa 08 (dh − FAC GEMB) sem ciclo anual + GIA constante; GEMB acaba em 2025,96.
- Resultado: volume oscila de +0,5 (2019) a −85 km³/a (2021); quase tudo vem do interior ≥150 km
  (+15 a −38 km³/a), coerente com anomalia de acumulação. Em massa (com firn) a oscilação cai de
  d.p. 30 para 8 Gt/a: −35, −41, −60, −48, −49, −48, −46 Gt/a (2019–2025). 2021 é o ano de maior
  perda; 2019–2020 menos negativos. Zona 0–50 km: −10 a −27 km³/a, picos em 2021 e 2023.
- Cubo × ATL15 concordam no sinal ano a ano; no interior diferem até ~10 km³/a (janelas de tempo
  não idênticas: ATL15 trimestral em 2019,0/…/2019,75).
- Limites: σ_res (2 g.l.) não inclui erro estrutural comum aos ciclos nem erro do GEMB; a
  estabilidade da massa depende do FAC modelado — é exatamente a variabilidade que o GEMB tira,
  então não é teste independente. 2019 menos negativo pode ser parcialmente ciclo 2 (2019,07) no
  limite do repeat-track.

## D17 — Série temporal longa da bacia (Fig. 11, 2026-12-05)
- Versão alongada (largura inteira, eixo de tempo comum) com as grandezas usuais da literatura de
  balanço de massa (IMBIE/Otosaka 2023: massa acumulada + nível do mar; Rignot 2019: orçamento
  anual SMB × descarga; Shepherd 2019: dh por época e zona): (a) altura média acumulada por zona
  de distância ao flutuante + ar do firn (GEMB) da bacia; (b) dh/dt médio por ano civil e zona;
  (c) massa acumulada por altimetria, GRACE-FO (k) e entrada–saída, eixo de nível do mar
  (362 Gt = 1 mm); (d) SMB, −D (com lateral litorânea) e balanço anual pelos três métodos.
- GRACE anual: MQO linear + ciclo anual nos meses de cada ano civil (só para a figura).
- Leitura: frente (0–50 km) perde −13 m em 7,6 anos, sem desacelerar; descarga sobe 117 → 124 Gt/a
  (2019–2024); a variação anual do balanço por entrada–saída vem do SMB (74–106 Gt/a). Altimetria e
  GRACE concordam ano a ano (≤ 8 Gt/a) exceto 2025 (−46 × −25 Gt/a); entrada–saída segue o mesmo
  padrão (2021 é o pior ano) mas ~15 Gt/a menos negativa (D11) e com amplitude interanual maior.

## D18 — Fechamento: a porta na linha subestimava a descarga (2026-12-05)
- Testes em scripts/03_balanco_massa/20_teste_fechamento.py (outputs/tables/fechamento_testes.csv):
  - T1 período comum 2019,0–2025,0: nada muda (alt −48,2; GRACE k −51,5; IOM −31,4).
  - T2 velocidade: MEaSUREs anual dá D 4–12 Gt/a MENOR que ITS_LIVE (mesmas faces), e a diferença
    cresce no tempo (ITS_LIVE acelera +1 Gt/a², MEaSUREs não) → piora o fechamento; vai para σ.
  - T3 espessura × MCoRDS 2009–18 (≤ 1 km das faces): BedMachine −3,6 % na linha (≈ +4 Gt/a de D),
    +0,8 % a 10 km. Radar não é independente (BedMachine o assimila); levado a 2015 com dh/dt atual.
  - T4 porta recuada d km, IOM e altimetria no MESMO domínio a montante: lacuna −15,7 (0 km), −4,8
    (5), −3,3 (10), −3,2 (20), −2,9 (30), −3,5 (40) Gt/a. O erro está na faixa de 0–5 km.
  - T5 H tomado 0,5/1/2 km para dentro: D na linha +4,6/+9,0/+14,5 Gt/a; a 10 km só +0,8/+1,6/+3,5.
  - T6 conservação na faixa 0–5 km: D(linha) esperado 125,5 contra 114,6 medido (−10,9 Gt/a).
  - Causa: espessura do BedMachine na última célula apoiada fina demais (gradiente forte de H e
    geometria antiga perto da linha). O fluxo "lateral litorâneo" de ~6 Gt/a da porta na linha
    some com a porta a 5 km (≈ 0): era artefato da mesma faixa.
- Decisão: porta oficial a PORTA_KM = 10 (platô de T4, H pouco sensível, radar sem viés, MEaSUREs
  com cobertura completa). IOM = [SMB − D − lateral] a montante (etapa 09, *_p10) + faixa 0–10 km
  pela altimetria (etapa 08, "<bacia>_faixa10km"; 2.596 km², −6,8 Gt/a). A faixa é ~16 % do IOM e
  vem da altimetria: o teste independente é a comparação no domínio a montante.
- Resultado Thwaites 2019–2025 (Gt/a): altimetria −48,0 ± 2,1; GRACE-FO k −51,5 ± 2,3;
  IOM −43,5 ± 11,3 (antes −31,4). Mesmo domínio a montante: alt −41,2 × IOM −36,7 (0,4σ).
  Haynes: alt −6,3; IOM −6,0 ± 2,6; GRACE k −4,3 (Haynes < 1 mascon).
- σ_IOM (Thwaites): SMB 8,7 (10 % declarado; GEMB × GSFC-FDM ≤ 4 %), velocidade estrutural 4,5
  (½|ITS_LIVE − MEaSUREs|), lateral interior 4,2, espessura 3,5, faixa 0,1. Com σ_SMB = 4 % o σ
  cai para ~7,5 e a lacuna até GRACE (8 Gt/a) fica ~1σ.
- Em aberto: qual produto de velocidade está certo (com MEaSUREs o IOM seria ≈ −35 Gt/a).
- Bedmap3 (etapa 21; baixado com autorização em 2026-12-05: bm3_thickness/uncertainty/masks.tif,
  UK PDC doi:10.5285/2d0e4791-8e20-46a3-80e4-f5f6716025d2, CC-BY 4.0, 3 × 361 MB, em
  data/externo/bedmap3/):
  - porta na linha: Bedmap3 +3,9 % mais espesso que o BedMachine (ponderado pelo fluxo; mediana
    +12 m) → D 123,2 contra 114,6 Gt/a. Confirma o radar (−3,6 %): o BedMachine é fino na linha.
    Metade das células da porta na linha é flutuante na máscara do Bedmap3 (418/888): a própria
    posição da linha é ambígua entre produtos — outro motivo para não medir D ali.
  - porta a 10 km: Bedmap3 +0,4 % (mediana −4 m) → D 124,6 contra 124,1 Gt/a. A descarga
    oficial não depende do modelo de espessura (Δ 0,5 Gt/a).
  - Convenção de firn: a 10 km a diferença é ~0 apesar de 23 m de firn no BedMachine → o
    Bedmap3 está na mesma convenção (gelo equivalente); a variante "menos firn" não se aplica.
  - Bedmap3 e BedMachine usam os mesmos levantamentos de radar: concordância a 10 km não é
    validação independente da espessura, só mostra que a interpolação não pesa ali.

## D19 — Basal da plataforma: domínio de aquisição e plano v2 (2026-12-05)
- Pedido: m_b da plataforma da Thwaites na resolução temporal do cubo apoiado (ciclo + janela
  anual), resolvendo a zona de aterramento, com velocidade sub-anual e investigação de mélange,
  desprendimento e fendas. Plano: docs/PLANO_BASAL.md (v2).
- Aquisição nova (etapa 22): caixa x −1710…−1480, y −520…−385 km; flutuante + oceano + apoiado a
  ≤ 20 km do flutuante ou das linhas InSAR 2016–2025 = 27.349 km²; 1.809 grânulos r007
  out/2018–set/2026; Harmony para todos; saída data/atl06_plataforma/.
- `extrair(lat_max=-74.9)` cortaria a frente: a etapa 22 usa −73,0.
- Velocidade: STAC itslive-granules tem 22–189 pares S1 por trimestre em todos os trimestres
  2018T4–2026T4 sobre TEIS e TWGT → velocidade por ciclo viável (etapa 25).
- Zona de aterramento: máscaras por época + caixa de balanço entre porta a 10 km em terra e limite hidrostático (β ≥ 0,9), com k da
  faixa limitado pelo β medido + mapa corrigido validado no ApRES G1–G4.
- Correção do usuário (mesmo dia): nada do projeto pai entra como conclusão. A linha de aterramento
  pelo ICESat-2 é testada aqui com método próprio (src/thwaites_dyn/linha_mare.py; critérios escritos antes em
  docs/CRITERIOS_LINHA_ATERRAMENTO.md). λ da viga limitado a 0,5–2 km pela física (com 3,5 km, x_G e
  λ trocavam e x_G escorregava 3 km no 1º sintético). ATL03 aprovado para trilhas escolhidas.

## D20 — Qual velocidade: ITS_LIVE × MEaSUREs × Sentinel-1 próprio (2026-12-06)
Revisa D18. Etapas 26 (`26_teste_velocidade.py`) e 27 (`27_velocidade_sentinel1.py`).
- Etapa 26 (produtos entre si, porta a 10 km, todas as faces; lacunas do MEaSUREs preenchidas com
  ITS_LIVE, cobertura MEaSUREs 97 % do fluxo): D(MEaSUREs) − D(ITS_LIVE) = −5,6 % na classe
  1000–2000 m/a (70 % do fluxo), −3,8 % > 2000, −22,8 % < 200; cresce no tempo (−5,3 % em
  2019/20 → −9,1 % em 2023/24). ITS_LIVE degradado a 1 km dá o mesmo D (não é resolução).
  Teste absoluto a montante (sem fluxo lateral): alt − IOM = −4,0 Gt/a com ITS_LIVE e −12,6 com
  MEaSUREs, estável de 10 a 60 km. Continuidade entre portas: não discrimina (resíduos < 1 Gt/a).
  (A 1ª versão descartava faces sem MEaSUREs e enviesava B e C; corrigido.)
- Etapa 27 (árbitro independente): rastreamento de amplitude Sentinel-1 IW GRDH HH, órbita 7,
  10 pares de 12 dias dez–fev 2019/20–2023/24, 20 m, chips 1,28 km, sobre o tronco que cruza a
  porta; leitura parcial do Planetary Computer, nenhuma cena gravada.
  - O offset de corregistro não pôde vir de gelo parado: nenhum chip < 30 m/a no recorte, e o
    gelo apoiado lento da Bear Peninsula não tem textura rastreável (erro de correlação ≈ 0,999).
    Ajustar offset e escala juntos falhou (k 0,92–1,10, degenerado: fluxo de direção quase única).
    Solução: offset pela componente transversal ao fluxo (deve ser zero; a direção varia entre
    tributários), depois k ao longo do fluxo com offset fixo, só em chips comuns aos dois produtos.
  - Resultado (média de 10 pares ± erro padrão entre pares; dp entre pares 3 %, maior que o
    bootstrap por par → sistemático por par):
    S1/ITS_LIVE k = 0,939 ± 0,010 (classes: 0,87 em 300–1000, 0,935 em 1000–2000, 0,947 > 2000);
    S1/MEaSUREs k = 0,991 ± 0,011 (0,95 / 0,990 / 0,994). Sem tendência temporal no k.
  - RACMO2.3p2 (projeto pai, só dado) × GEMB no domínio a montante 2019–2022: razão 0,96–1,00 →
    o SMB não explica a diferença do teste de massa.
- Decisão: velocidade observada manda. D oficial = K_S1 · D(ITS_LIVE), K_S1 = 0,939 ± 0,022
  (ep ⊕ 0,02 sistemático declarado). Série homogênea 2018–2025; nos anos comuns concorda com o
  MEaSUREs (116,9 contra 115,6 Gt/a). σ_u,estr = σ_K·D (2,8 Gt/a na Thwaites).
- Consequência (honesta): o fechamento de D18 (0,4σ) era em parte fortuito — o ITS_LIVE 6 % rápido
  compensava. Agora, Thwaites 2019–2025: IOM −35,9 ± 10,7 contra altimetria −48,0 ± 2,1 e GRACE-FO
  −51,5 ± 2,3 (1,1σ e 1,5σ). Haynes fecha (−5,3 / −6,3 / −4,3). Falta ~12 Gt/a na Thwaites, ≈ 14 %
  do SMB a montante ou 10 % de D. Espessura descartada a 10 km (Bedmap3 +0,4 %, radar +0,8 %).
  Restam: SMB (GEMB e RACMO concordam, mas compartilham forçante ERA5; MAR não testado — exigiria
  download), firn/densidade da altimetria (mas o GRACE, independente, concorda com ela), e a
  tendência de D, que diverge entre produtos (ITS_LIVE calibrado sobe ~1 Gt/a/a; MEaSUREs cai).
- Limitações: pares só de verão (retrato contra média anual; sazonalidade não testada); MEaSUREs
  também usa Sentinel-1 (processamento independente, mesmo sensor); recorte S1 só no tronco da
  Thwaites, K aplicado também à Haynes; classe lenta sujeita a pixel-locking (0,5 px em 12 d).
- Saídas: outputs/tables/velocidade_testes.csv, velocidade_porta10_faces.csv,
  velocidade_s1_chips.csv, velocidade_s1_ajuste.csv, velocidade_s1_resumo.csv; cache
  data/interim/s1_chips/.

## D21 — Linha de aterramento: InSAR por época, não ICESat-2 (2026-12-06)
- Teste próprio, critérios escritos antes (docs/CRITERIOS_LINHA_ATERRAMENTO.md; nada do projeto
  pai usado como conclusão). Modelo lagrangiano src/thwaites_dyn/linha_mare.py (leito fixo + material advectado
  + geometria euleriana + flexão de viga), etapas 23a–23e.
- x_G pela flexão de maré: não mensurável por trilha × ano (2–4 passagens/ano). x_A (fronteira de
  advecção): passa no sintético (RMSE ~0,4 km), reprova no real — +1,8 km para o mar do InSAR da
  mesma época, MAD 2,4–3,2 km, d.p. entre anos 1,1 km mediano (InSAR 0,35 km). Causa não achada;
  obliquidade (trilhas ≤ 20° do fluxo), IC e nº de passagens descartados.
- Decisão: máscaras anuais da zona de aterramento pelas linhas InSAR datadas (CSK 2016–17 e
  2019–21, ALOS-2 2022 com só 2 interferogramas, ICEYE/RCM 2023, RCM/SAOCOM/S1 2024–25; **2018 sem
  linha** no conjunto atual → usa a vizinha, com a distância no envelope). Faixa pela caixa de
  balanço (PLANO_BASAL 3.4 b) com k no envelope 1–9,34 enquanto β não for medido.
- Aberto: β multi-anual por cruzamento (14–28 passagens) só para estreitar o k da caixa.

## D22 — SMB do MAR como terceiro modelo: não fecha a lacuna do IOM (2026-12-06)

**Pergunta.** Depois da D20 o IOM da Thwaites (−35,9 ± 10,7 Gt/a) fica ~12 Gt/a menos negativo que a
altimetria (−48,0) e o GRACE-FO corrigido (−51,5); a lacuna está nos anos de SMB alto (2019–20).
Seria o GEMB superestimando o SMB?

**Dado novo.** MARv3.14.3, 25 km, diário, forçado por ERA5 (ULiège, ftp.climato.be/fettweis), 2018–2025,
lido parcialmente por HTTP (só SMB no recorte da ASE; nada do arquivo de 1,1 GB por ano fica em disco).
Etapa 28 → `data/auxiliares/mar_smb_ase.nc`, `outputs/tables/smb_modelos_dominio.csv`.

**Resultado (domínio a montante da porta de 10 km, 2019–2024).**
- Thwaites: SMB GEMB 87,1, MAR 97,3 Gt/a (MAR/GEMB 1,117). IOM com MAR −25,8 Gt/a (contra −35,9 com
  GEMB): a lacuna em relação à altimetria passa de 12 para 22 Gt/a. O MAR vai no sentido contrário.
- Haynes: MAR/GEMB 0,962; IOM −5,6 contra −5,3 Gt/a (insensível).
- Nos mesmos 147 pontos do RACMO2.3p2 (2019–22): GEMB 581, MAR 603, RACMO 570 kg m⁻² a⁻¹. Os três
  concordam em ~5 %. A comparação anterior "RACMO/GEMB 0,96–1,00" se confirma; a coluna RACMO da
  tabela (média de pontos) não é comparável, ela superpesa a costa.

**Decisão.**
1. GEMB continua como SMB central. É o mais baixo dos três (o mais favorável ao fechamento); isso
   tem de ser dito no artigo.
2. O σ_SMB de 10 % (8,7 Gt/a na Thwaites) já cobre a distância MAR − GEMB (10,2): não aumentar.
3. A linha "entrada-saida (SMB MAR)" entra em `fechamento_taxas.csv` como sensibilidade.
4. O SMB deixa de ser candidato a explicar a lacuna. Para fechar, os três modelos teriam de estar
   ≥14 % altos juntos (SMB necessário ~75 Gt/a).

**Candidatos que restam, em aberto.**
- D maior: espessura na porta de 10 km. Com ITS_LIVE sem calibrar (D 124) a lacuna cairia para ~4,5 Gt/a (IOM ≈ −43,5). A
  calibração S1 é evidência independente, porém, e não pode ser desfeita para fechar o balanço.
  Também falta testar a K_S1 de verão fora do verão.
- Densidade e firn da altimetria na faixa de SMB alto.
- Variabilidade 2019–20: anomalia de acumulação que a altimetria registra como firn e o IOM como
  massa.

## D23 — Firn: três modelos, teste anual com GRACE e σ_firn de 30 % → 50 % (2026-12-06)

**Pergunta.** A massa altimétrica é 917·(dh − ΔFAC), com o FAC do GEMB. O GEMB diz que o ar do firn
cresce +5,2 km³/a na Thwaites em 2019–2025. Se isso estiver superestimado, a altimetria fica
negativa demais e explica parte da lacuna de ~12 Gt/a em relação ao IOM.

**Dados (do projeto pai; só os dados, nenhuma conclusão).** IMAU-FDM v1.2A (RACMO2.3p2, ~27 km,
"detrended", 2018,5–2023,9) e GSFC-FDM v1.2.1 (MERRA-2, 12,5 km, 2019,0–2022,5, fill mascarado).
O IMAU cobre só 60 % da Thwaites (falta o leste). Comparação na área comum; fora dela fica o GEMB.
Etapa 29 → `firn_modelos_taxas.csv`, `firn_teste_anual_thwaites.csv`.

**Resultado 1 — modelos (dFAC/dt na área comum, km³/a).**
- 2019,0–2022,5: GEMB 6,9, IMAU 8,6, GSFC 2,1. A altimetria vai de −46,3 (GEMB) a −41,9 (GSFC) e
  −47,8 (IMAU).
- 2019–2024: GEMB 3,7, IMAU 3,1.
- Só o GSFC reduz a lacuna, e no máximo em ~4,4 Gt/a. O firn não fecha o balanço.

**Resultado 2 — teste anual (Thwaites, 2019–2024).** Resposta da variação anual de massa à
anomalia de SMB do GEMB:

| Método | Resposta | Média (Gt/a) |
|---|---|---|
| altimetria | 0,50 ± 0,25 | −44,8 |
| IOM | 1,06 ± 0,04 | −35,9 |
| GRACE corrigido | 0,97 ± 0,15 | −48,7 |
| GRACE bruto | 0,73 ± 0,11 | −36,5 |

- A diferença GRACE − IOM é quase constante (−13 a −16 Gt/a, exceto 2024). A diferença
  alt − IOM segue a anomalia de SMB: −11 a −20 nos anos úmidos (2019, 2020, 2022), −4 a +2 nos
  secos.
- Leitura: a variabilidade interanual do SMB é real como massa (o GRACE a vê), e a altimetria com
  o FAC do GEMB/IMAU sub-registra a massa dos anos úmidos. O ar posto na neve nova está alto
  demais, ou falta a densificação rápida. Com n = 6 é indício, não prova (alt × GRACE corrigido:
  1,6σ).
- A anomalia tem média zero no período. Por isso o erro de firn espalha os anos mas NÃO explica a
  lacuna média (~9 Gt/a no intercepto).
- O nível médio da lacuna depende do k do GRACE. O IOM concorda com o GRACE bruto (−36,5 × −35,9);
  a altimetria concorda com o corrigido (−48,7 × −44,8). A questão IOM × altimetria vira a questão
  do k (D8), que é estrutural.

**Decisão.**
1. GEMB continua como firn central.
2. F_FAC_REL vai de 0,30 (sem justificativa) para 0,50, igual a dp(três modelos)/GEMB = 0,48. O σ
   da altimetria da Thwaites vai de 2,08 para 2,53 Gt/a. Taxas inalteradas.
3. O teste anual entra no artigo: é a primeira evidência, nos três métodos, de onde a lacuna
   aparece.
4. Em aberto:
   - o k do GRACE (emulação só terra);
   - um teste do FAC com o ATL15 ou com a altimetria sazonal (amplitude do ciclo);
   - um firn forçado pelo MAR.

## D26 — Caixa de balanço da zona de aterramento: primeiro resultado (2026-12-06)
- Desenho e critérios antes: docs/CAIXA_ATERRAMENTO.md; código experimentos/linha_aterramento/28b_caixa_aterramento.py
  (caixa fixa no espaço, d assinada à união das linhas InSAR 2019–2025; dM/dt Euleriano do ATL06
  r007 com resposta à maré medida por classe de distância; fluxos BedMachine + ITS_LIVE × K_S1).
- Busca por soluções em repositórios (docs/LITERATURA.md): ninguém publicou código da caixa;
  tsutterley/Grounding-Zones tem a viga elástica (útil como verificação), sem advecção.
- Resultado 2019–2025 (Gt/a): R_M = 5 km **49,3 ± 8,5** (envelope de k 45,4–53,3); tronco + TWGT
  37,0 ± 5,8; TEIS + leste 12,1 ± 3,3. R_M = 3 / 8 km: 32,1 / 63,7. Controle apoiado −1,8 ± 3,4.
- Critérios: controle aprovado (parcialmente circular: H do BedMachine por conservação de massa);
  γ aprovado no agregado (0,88 flutuante, −0,08 apoiado) e reprovado por classe em 3–9 km (0,5–0,7)
  → k central pela viga (λ 0,5–2 km), γ só como cota baixa; R_M monotônico; variabilidade anual
  NÃO demonstrada (σ independente subestima ~3×, medido no controle) → só a média do período.
- Corrigido antes da rodada final: errbed não é σ de espessura no flutuante (σ_fb 3,2 m declarado
  no lugar); corte |a| < 3 m atenuava γ (Huber no lugar); rótulos leste/oeste trocados.
- Limitação dominante: H da porta de mar (BedMachine 2015 + extrapolação) com σ declarado. Próximo:
  H hidrostático do próprio ICESat-2 na porta; γ com outro modelo de maré; separar da etapa 27.

## D24 — O k do GRACE se sustenta; o GRACE confirma a altimetria na escala regional (2026-12-06)

**Pergunta.** Depois da D23, decidir entre IOM e altimetria virou decidir o k = 1,34. Etapa 31,
sem dado novo, período do ATL15 (2019,0–2026,0) → `grace_vazamento_mascons.csv`,
`grace_vazamento_teste.csv`.

**Resultado.**
1. **Soma dos 8 mascons que tocam Thwaites/Haynes** (~0,9 milhão de km²; inclui PIG e
   Pope/Smith/Kohler): GRACE observado −148,1 Gt/a; altimetria ATL15 sem firn (GEMB) −147,7 Gt/a.
   Razão 1,003. Nos mascons com |verdade| > 5 Gt/a, 1,06. O GRACE recupera o total regional. O k é
   só a partilha DENTRO dos mascons; não há perda de sinal para o oceano ou para fora da região.
2. **Mascon a mascon há troca entre vizinhos.** O 4482 (costa: tronco Thwaites + PIG) registra
   0,77 da verdade, e o 4508 (interior, 82 % Thwaites) registra 1,54. Isso é regularização,
   coerente com a emulação.
3. **Thwaites:**
   - k com verdade bruta 1,34 → −49,7;
   - k com verdade sem firn 1,32 → −49,2;
   - partilha da massa OBSERVADA de cada mascon pelo padrão da altimetria → −49,5 Gt/a.
   - GRACE bruto (área) −37,2.
   - O firn quase não mexe no k.
4. **GIA de Willen 2025** como massa vista pela gravimetria: +8,3 Gt/a na Thwaites. É circular
   (D7) e não entra no fechamento. Mostra apenas que o termo que o ICE6G-D do JPL pode deixar de
   remover na ASE é da ordem da lacuna e vai no sentido de tornar o GRACE MAIS negativo.

**Leitura.**
- O GRACE corrigido não é estimativa independente da Thwaites isolada: a partilha usa o padrão
  da altimetria.
- Mas o total regional é independente e concorda com a altimetria a 0,3 %.
- Então o IOM é o termo fora (~12 Gt/a menos negativo na Thwaites), e não a altimetria.

**Suspeitos do IOM em ordem:**
1. A calibração S1 da velocidade (D20). Ela foi o que abriu a lacuna. Tem pares só de verão e é
   escala de mapa EPSG:3031 (~1 % a 75°S). O MEaSUREs concorda com ela, mas também usa S1.
2. A espessura na porta. Radar e Bedmap3 concordam a ≤ 1 %, mas não são independentes do
   BedMachine.
3. O SMB está descartado (D22).

**Decisão.** k = 1,34 mantido. O GRACE corrigido continua como referência; o bruto não é
estimativa da bacia.

## D27 — Porta de mar com espessura medida pelo ICESat-2 (2026-12-06)
- 28c: N_mar −1,65 m (oceano aberto, p10 por passagem); DTU15 do arquivo (+0,24) descartado.
- ΔH (ICESat-2 − BedMachine extrapolado) a 5 km: tronco −88 m (IC −118/−65), TEIS −13 ± 15.
- Desvio declarado: H medido adotado também no tronco, contra a regra de precisão (IC ≤ 15 m),
  porque a medida refuta a ausência de viés do BedMachine extrapolado (88 m ≈ 3× o σ declarado).
- Caixa R_M = 5 km: **60,6 ± 6,3 Gt/a** (envelope de k 55–65); tronco 47,6 ± 5,3; TEIS 12,8 ± 1,7;
  R_M 8 km 60,1 ± 8,4 (≈ igual: derretimento concentrado nos primeiros 5 km). Regra estrita:
  49,4 ± 8,6. Só média 2019–2025.

## D28 — Método padrão da literatura também reprova na Thwaites (2026-12-06)
- F/H por anomalias de passagens repetidas (Li et al. 2020/2022), uma posição por trilha em
  2019–26: F a 3–10 km do InSAR (mediana), ≤ 22 % a ≤ 1 km. No período de Li (18 meses) só 4
  cruzamentos têm passagens suficientes. IS2GZANT: 0 pontos F/H na Thwaites; I_b concorda com o
  InSAR só abaixo de 1 km/a.
- Causa física: a referência do método (média das passagens) não fica parada em gelo de 1–4 km/a;
  a anomalia de advecção (4–13 m) é 10–30× o sinal de maré (0,4 m).
- Mantida a D21: linha anual pelo InSAR. O ICESat-2 serve à faixa pela caixa de balanço (D26–D27).
- Ainda não testado: I_b próprio com ATL03 (resolução de metros) em gelo < 1 km/a como
  complemento onde não há InSAR (2018, trechos de 2022).

## D25 — O adelgaçamento dinâmico avança para o interior? Sem resposta com 7 anos de ICESat-2 (2026-12-06)

**Pergunta.** A perda dinâmica da Thwaites está se propagando rio acima, e com que velocidade?
Etapa 32 → `propagacao_perfis.csv`, `propagacao_ajuste.csv`, `propagacao_mapa_b_*.csv`,
`propagacao_regioes.csv`. Dados: taxas anuais independentes 2019–2025 (cubo e ATL15, etapa 19).

**Método.** O dh/dt anual é dominado pela neve. Três separações do sinal dinâmico:
1. modelo GEMB (FAC + anomalia de SMB);
2. rápido (v ≥ 100 m/a) − lento (v < 25 m/a) na mesma faixa de distância à linha de aterramento;
3. ajuste por faixa e por célula, taxa = a + b·t + c·SMBa.

O b é a aceleração do adelgaçamento. A propagação foi estimada por b = −c_p·R'(d).

**Resultado.**
- **Separação 1:** sobrecorrige os anos úmidos (D23). Descartada.
- **Separação 3, por faixa:** b_rápido − b_lento ≈ −0,012 m/a² a 180–250 km, nos dois produtos,
  com c_p ≈ 3 km/a (IC90 0,7–5).
- **O mapa desmonta isso.** O b ≈ −0,02 a −0,04 m/a² aparece também no gelo lento e médio do
  interior: é tendência de neve/firn com memória (compactação depois de 2019–20), que a anomalia
  de SMB do ano não captura. Com referência lenta local (≤ 40 km), o interior dá −0,010 (cubo) e
  0,000 (ATL15). Cubo e ATL15 concordam no padrão do b rápido (r = 0,69 em células de 10 km),
  mas vêm do mesmo ICESat-2.
- **Por região (rápido − lento, série anual, ~5 g.l.), b_dif em m/a²:**

| Região | Cubo | ATL15 |
|---|---|---|
| tronco central | +0,06 ± 0,04 | +0,07 ± 0,08 |
| setor NO junto à linha | −0,02 ± 0,04 | −0,07 ± 0,05 |
| tributários leste | −0,009 ± 0,015 | −0,004 ± 0,011 |
| sul | −0,02 ± 0,04 | −0,005 ± 0,05 |

  Nada passa de ~1,4σ.
- **Velocidade ITS_LIVE 2018→2025** (gelo rápido): setor NO junto à linha +32 % (308 → 407 m/a);
  sul +13 %; tronco central +5 %; leste −4 %. No interior (180–250 km), +0,45 %/a com IQR
  −0,3 a +1,4 %/a. É a ordem de grandeza que uma propagação exigiria (~0,4 %/a), mas não
  significativa.

**Conclusão.**
- **Limite de detecção:** uma propagação de 3–5 km/a sobre um perfil R' ≈ 0,003 m/a por km daria
  b ≈ 0,01–0,015 m/a². Isso está abaixo da incerteza de 7 anos, dominada pela escolha da
  referência de neve/firn. Limite superior c_p ≲ 5 km/a, sem detecção.
- **Linha de base:** a pergunta exige ≥ 15–20 anos (ICESat 2003–09, CryoSat-2 2010–, REMA strips
  2010–20). Nesse prazo, 3–5 km/a dariam 50–100 km de deslocamento, facilmente medível.
- **Pista física para seguir:** o setor NO junto à linha acelerou 32 %, com adelgaçamento
  tendendo a acelerar, mas ainda sem significância.

**Descartado como resultado:** o c_p ≈ 3 km/a do ajuste por faixa (artefato de firn).

## D29 — Quebra de declividade (I_b) com ATL03 também reprova (2026-12-06)
- Etapa Q (critérios antes em docs/CRITERIOS_LINHA_ATERRAMENTO.md; experimentos/linha_aterramento/23g_linha_ib_atl03.py),
  com os 278 grânulos ATL03 das 9 RGT (275 ok, 1 vazio, .h5 apagados).
- I_b por passagem (caixas de 5 m, L 250/500/1.000 m, janela ±10 km) contra o InSAR do mesmo ano:
  gelo < 1 km/a mediana |d| 4,6–5,0 km, ≤ 19 % a ≤ 1 km; ≥ 1 km/a 7,7–8,3 km. ATL06 (100 m)
  igual: 4,0–4,5 km. Nenhuma combinação passa; o ATL03 não ganha do ATL06.
- Os feixes concordam entre si (66–95 % a ≤ 0,5 km): o detector acha uma feição real da
  topografia, só que não é a linha (ondulações forçadas pelo leito, margens).
- IS2GZANT I_b na métrica rigorosa: gelo < 1 km/a 0,60 km, 64 % a ≤ 1 km; só 2019–20.
- O detector não foi ajustado olhando o InSAR (seria calibrar no alvo).
- Fecha a D28: nenhum método com ICESat-2 dá a linha anual na Thwaites. Mantida a D21. 2018 e os
  trechos de 2022 sem InSAR ficam sem linha; o IS2GZANT serve só de verificação em gelo lento.
- Numeração: D26–D28 se chamavam D22–D24 até esta data (colisão com a frente da bacia).

## D30 — I_b guiado pela linha anterior não ganha da persistência (2026-12-06)
- Etapa Q2 (critérios antes; experimentos/linha_aterramento/23h_linha_ib_restrita.py): busca do I_b restrita a ±2 km
  (e ±1 km) da linha InSAR do ano anterior, na mesma trilha, contra o chute "a linha ficou onde
  estava".
- Primário (ATL03, L 500 m, gelo < 1 km/a): erro 1,26 km contra 0,99 km da persistência; direção
  da migração certa em 32 %; o I_b segue em parte a janela (inclinação 0,55). As 16 combinações
  pioram sobre a persistência.
- A linha recua em 61–85 % dos casos; o I_b não acompanha o recuo anual.
- Fecha a questão: nenhum uso do ICESat-2 — livre, padrão da literatura, ou guiado — dá a linha
  anual na Thwaites. A linha fica só no InSAR (D21), sem exceção; 2018 e 2022 parcial sem linha.

## D31 — Linha de base ICESat/GLAS 2003–2009: o adelgaçamento dinâmico se aprofundou e avançou para o interior (2026-12-06)

> **Superada pela D34.** O QC "central" desta decisão (1 pico + elv_cloud_flg = 0) apagava as
> campanhas 2008,9–2009,8 e 85 % da 2004,4. Os números válidos estão na D34; a conclusão não muda.

**Pergunta.** A mesma da D25, que 7 anos de ICESat-2 não resolvem: o adelgaçamento dinâmico da
Thwaites avança para o interior, e com que velocidade?

**Dado novo.** GLAH12 Release 34, 637 grânulos (etapa 33: um por vez, `.h5` apagado em finally;
624 com dado, 152 MB em Parquet).

**Convenções (dicionário do GLAH12 e histórico de versões, NSIDC).**
- h_WGS84 = d_elev + d_satElevCorr − d_deltaEllip.
- Maré já aplicada; G−C já aplicada no R34.
- sat_corr_flg 3/4 excluídos.

**Método (etapa 34).**
- **Superfície de referência:** cada disparo GLAS é comparado a um plano local do ICESat-2
  (altura em 2022,0, raio 500 m, ≥ 5 pontos de ≥ 2 pares de trilhas), mais o ciclo anual do
  ICESat-2 no instante do disparo.
- **QC por variante:** a variante escolhida é a de menor MAD no gelo lento entre as que mantêm
  ≥ 50 %, que deu "1 pico + sem nuvem" (MAD 0,065 m).
- **Ajuste por célula de 2 km:** r = c0 + c1(t − 2006).
  - R_GLAS = c1 (2003–09);
  - R_long = −c0/16;
  - R_IS2 = mediana do b do ICESat-2.
  - σ conta as campanhas como unidade independente.
- **Pareamento:** só células com R_GLAS e R_IS2, para a mesma geometria nas duas épocas.
- **Perfil dinâmico:** mediana do gelo rápido (v ≥ 100 m/a) por faixa de 10 km da linha de
  aterramento, menos a mediana do gelo lento (v < 25 m/a) a ≥ 120 km da mesma época. Perto da costa
  não há gelo lento, e a referência retira o sinal comum de neve/firn e o viés entre missões.
- **Incerteza:** bootstrap de 2000 reamostras por blocos de 25 × 25 km.
- **Saídas:** `glas_perfil_pareado.csv`, `glas_frente_pareada.csv`; Fig. 12.

**Resultado.**
- **Aprofundamento:** de 2003–09 a 2019–25, o adelgaçamento dinâmico do gelo rápido aumentou
  0,4–0,8 m/a em toda a faixa de 20–120 km (IC90 exclui zero em todas as faixas). A 120–230 km
  aumentou 0,1–0,3 m/a, com IC90 também excluindo zero. Perto da linha (0–20 km) o IC90 inclui
  zero: poucas células.
- **Avanço dos contornos:**

| Contorno | 2003–09 | 2019–25 | Deslocamento (IC90) | km/a |
|---|---|---|---|---|
| −1 m/a | 23 km | 44 km | +22 km (15–34) | 1,3 |
| −0,5 m/a | 38 km | 135 km | +98 km (74–109) | 6 |
| −0,25 m/a | 96 km | 248 km | +152 km (69–196) | 9,5 |

- **Leitura:** a velocidade depende do contorno, logo não é uma onda que translada. É um perfil
  que se aprofunda e se alarga. O −0,5 cruza uma parte quase plana do perfil de 2019–25 (−0,5 a
  −0,7 m/a entre 40 e 130 km), por isso a posição dele é mal condicionada. A medida robusta é o
  perfil da diferença (Fig. 12b), não a distância de um contorno.
- **R_long (2006→2022)** é tão ou mais negativo que R_IS2 a 0–60 km. Isso indica que boa parte da
  intensificação junto à linha aconteceu antes de 2019. É indício, não teste: depende do viés
  absoluto GLAS–ICESat-2, que a referência lenta só remove em média.

**Limitações.**
- **Firn não modelado:** é tratado só pela referência lenta. Uma diferença de firn entre o
  gelo rápido (mais baixo, mais perto da costa) e o lento a ≥ 120 km não é removida.
- **Poucas células na costa:** 14–18 células rápidas por faixa a 0–40 km.
- **Viés entre campanhas do GLAS (Borsa et al. 2014):** é modo comum e sai na referência
  lenta, mas o termo dependente de declividade ou rugosidade não sai.
- **Literatura:** Konrad et al. (2017, GRL) já mediram propagação de 10–12 km/a nas linhas de
  fluxo centrais da Thwaites até 2015 (ICESat + Envisat + CryoSat-2, limiar por linha de fluxo).
  O deslocamento aqui é compatível com essa ordem para os contornos rasos. A novidade possível
  está em três pontos:
  - estender até 2019–25 com laser nas duas pontas;
  - mostrar que a velocidade depende do contorno (aprofundamento, não translação);
  - mostrar que junto à linha a intensificação parece ter ocorrido antes de 2019.

- **IC do bootstrap:** mede só a amostragem espacial. Não inclui o erro sistemático do GLAS, e por
  isso as faixas estreitas acima de 120 km são otimistas.

**Sensibilidade.** Arquivos `glas_*_qc1picoganho200IceSVar.csv` e `glas_*_r300.csv`.

| Caso | 20–120 km | 120–230 km | Desl. −1 | Desl. −0,5 | Desl. −0,25 |
|---|---|---|---|---|---|
| central (1 pico + sem nuvem, 500 m) | −0,53 | −0,19 | +22 | +98 | +152 |
| QC 1 pico + ganho<200 + IceSVar<0,035 (83 % dos disparos) | −0,49 | −0,18 | +21 | +84 | +150 |
| plano com raio de 300 m | −0,53 | −0,18 | +21 | +101 | +139 |

As duas faixas são a mediana da mudança, em m/a; os deslocamentos estão em km. O resultado não
depende do QC nem do raio do plano.

## D32 — Linha de aterramento com ICESat-2: limite físico da maré por trilha, taxa hidrostática plurianual amortecida e curva de flexão agregada (2026-12-06)

**Pergunta.** Após D21/D28–D30 (falha de maré anual, x_A, Li et al. e I_b), existe outra formulação
física com o ICESat-2 que vença a persistência ou defina com rigor o limite físico na Thwaites?
Etapas S4–S6 (`pipeline/23i`, `23j`, `23k`; critérios escritos antes em
`docs/CRITERIOS_LINHA_ATERRAMENTO.md`).

**Resultado 1 — Posição anual (S4-A e S6-A): reprovada contra deriva constante.**
- O modelo hidrostático diferencial (Konrad et al. 2018: Δx = −Δh / s_af, L = 2 km, BedMachine v4.1)
  sem parâmetros calibrados vence a persistência pura (376 vs 391 m, p = 0,034; em v < 1 km/a: 352 vs
  382 m, p = 0,021), e com amortecimento η = 0,34 (LOO fora da amostra) cai para 342 vs 391 m
  (p = 0,006).
- **Porém perde de uma deriva constante sem ICESat-2** (`x_prev + c·gap`: 307 m no geral, 274 m em
  v < 1 km/a; p_der = 0,40–0,92). Na escala de 1 ano, o recuo real (~0,1–0,2 km/a) é menor que a
  dispersão anual do InSAR (~0,35 km) + ruído anual de Δh. **Mantida D21/D30: posição anual fica só
  no InSAR.**

**Resultado 2 — Limite físico da flexão de maré por trilha (S5) e curva agregada da geleira (S6-C).**
- Diferenças lagrangianas em pares de ciclos consecutivos (91–182 dias, 2019–2026) removem ~64 % da
  variância de advecção no flutuante (σ_eul 4,84 → σ_lag 1,25 m) e recuperam a maré (γ_terra 0,12;
  γ_mar 0,92), ao contrário de 23f.
- **Limite físico demonstrado:** sobra um resíduo irredutível σ_lag = 0,96 m (u < 1 km/a) a 2,68 m
  (1 ≤ u < 2 km/a) por deformação/fendas/fluxo transversal em 91 dias. Com N ≈ 9 pares úteis e
  sd(ΔT) ≈ 0,49 m, σ_γ teórico por classe de 500 m é 0,68–3,64 → x_G individual erra 2,5–4,6 km.
  Atingir σ_γ ≤ 0,15 numa trilha exigiria ~150–290 pares (~38–72 anos de ICESat-2).
- **Curva agregada da Thwaites (S6-C, 32–40 cruzamentos alinhados ao InSAR):** γ = 0,02–0,10 em
  d ≤ 0 km, salta para 0,39 ± 0,10 em +1 km (com inversão σ_lag < σ_eul em d = 0→+1 km), atinge
  0,74–0,79 em +4–5 km e 0,91–0,94 em +9–10 km. Quantifica a zona de flexão efetiva da Thwaites
  (~4–6 km até ~80 % da maré, ~9 km até hidrostático pleno), consistente com a caixa de balanço (D27).

**Resultado 3 — Taxa de migração plurianual 2019–2025 (S4-B e S6-B): sinal real, amortecido a ~48 %.**
- A partir de x_ini (InSAR inicial), o afinamento plurianual ḣ do ICESat-2 + declividade hidrostática
  s_af prevê a ordenação espacial das taxas de recuo InSAR (Spearman ρ = 0,553, p < 0,0001 em 48
  cruzamentos; ρ = 0,527, p = 0,004 agregando nas 28 RGTs únicas).
- O recuo InSAR observado é ~48 % da previsão hidrostática pura de Konrad et al. (2018) (η = 0,48;
  sem leito: η = 0,31). Em LOO fora da amostra (48 cruzamentos, s_af ≤ −0,002), passa nos 4 critérios:
  erro 80 m/a vs 102 m/a de r = 0 (p = 0,015) e vs 111 m/a da taxa constante sem ICESat-2 (p = 0,038),
  com σ_emp = 110 m/a calibrado (cobertura 60,4 %).
- **Limitações declaradas:** exige x_ini (sem ele, `centro0` reprova); no corte mais restrito
  s_af ≤ −0,005 (n = 43) o ganho sobre a constante é marginal (p = 0,070); agregando estritamente por
  RGT única (n = 28), o erro cai de 100 para 87 m/a mas sem significância no Wilcoxon (p = 0,10 vs
  r = 0; p = 0,28 vs constante). Resultado publicável como evidência de amortecimento não-hidrostático
  (~50 %) e controle espacial de taxas plurianuais, não como substituto do InSAR para posições anuais.


## D33 — Auditoria da D32 e verificação da curva de maré (2026-12-06)
- **Taxa plurianual (S6-B):** não aprovada pela regra declarada.
  - O primário (s_af ≤ −0,005) reprova contra a taxa constante; por RGT, a sensibilidade também.
  - A ordenação espacial (ρ 0,55) não é específica do modelo: só a rapidez dá ρ 0,51 (0,65 por
    RGT), e a parcial de r_hid dada a rapidez é 0,23 (p = 0,11).
  - O fator do recuo observado sobre o hidrostático fica entre ~0,45 e ~0,75 (diluição), não 0,48.
- **Curva de maré (S7):**
  - o degrau em +1 km é real (não é troca de estimador);
  - não há aterramento intermitente (maré alta = maré baixa);
  - a zona larga (γ < 0,8 até 8 km) é borrão da linha que migra mais viés do modelo de maré do
    ATL06;
  - com linha estável e CATS2008: ~4 km até a resposta plena, compatível com viga elástica
    (λ ≤ 2,5 km).
  - Vale para a caixa (D26–D27): o k pela viga com λ 0,5–2,5 km se sustenta.
- **"Limite físico de 38–72 anos" (S5):** é limite deste estimador. O resíduo de 1–2,7 m não foi
  atribuído.
- Mantida a D21/D30: linha anual só pelo InSAR.

## D34 — GLAS × ICESat-2 com efeitos fixos: mais dado na costa, erro sistemático do GLAS medido, QC de nuvem descartado (2026-12-06)

**Motivo.** Duas limitações da D31: poucas células perto da costa e IC sem o erro sistemático do
GLAS. É reprocessamento e análise do dado já baixado; nenhum dado novo.

**Erro encontrado: o filtro de nuvem.**
- `elv_cloud_flg` vale 1 em ~100 % dos disparos das campanhas 2008,9, 2009,2 e 2009,8, e em 85 %
  da 2004,4. Nessas campanhas a flag não informa nada.
- A escolha da D31 por MAD mínimo premiou um filtro que apagava campanhas inteiras.
- Correção (etapa 34): a variante só é elegível se retém ≥ 30 % de cada campanha. A escolhida
  passa a ser "1 pico + ganho < 200 + IceSVar < 0,035", só forma de onda.

**Método (etapa 35).**
- Mediana por célula de 2 km × campanha, com o modelo r_ck = α_c + δ_k + β_faixa·(t − 2006),
  ajustado por IRLS (Huber).
- δ_k é o viés comum de cada campanha, tirado do gelo lento a ≥ 120 km. Substitui a referência
  lenta da D31 campanha a campanha, não só na tendência.
- Entra toda célula com ≥ 2 campanhas.
- Bootstrap de 400 reamostras em dois níveis: blocos de 25 km e campanhas, ambos com reposição.
- σ sistemático, somado em quadratura:
  - viés de campanha variável no espaço: δ_k em 6 grupos do gelo lento, d.p. das tendências entre
    grupos = 0,031 m/a;
  - dependência de declividade (REMA): dγ/dt = −0,042 ± 0,021 m a⁻¹ por grau. Não é subtraído, só
    entra como σ: 0,03–0,06 m/a perto da costa.

**Resultado.**
- **Costa:** 37–49 células rápidas por faixa de 10 km a 0–40 km (eram 14–18). O IC a 0–20 km
  continua incluindo zero: σ_boot 1,0 e 0,37 m/a. O limite ali é a heterogeneidade real entre
  células (tronco × setor NO) e o viés de campanha, não o número de células.
- **Erro sistemático do GLAS:** ≤ 0,06 m/a. É pequeno frente ao sinal; a incerteza é dominada
  pela amostragem.
- **Mudança 2003–09 → 2019–25, IC90 total:**
  - 20–120 km: −0,33 a −0,56 m/a, IC exclui zero em todas as faixas;
  - 120–280 km: −0,09 a −0,31 m/a, IC total (gaussiano, ±1,645σ_total) também exclui zero.
    Ressalva: na faixa 120–130 km o percentil do bootstrap sozinho chega a +0,003 m/a.
    Além de 240 km só 3–9 células rápidas por faixa.
- **Avanço dos contornos (IC90 do bootstrap):**

| Contorno | 2003–09 | 2019–25 | Deslocamento (IC90) | Velocidade |
|---|---|---|---|---|
| −1 m/a | 24 km | 45 km | +21 km (10–28) | ~1,3 km/a |
| −0,5 m/a | 51 km | 136 km | +85 km (65–97) | ~5 km/a |
| −0,25 m/a | 98 km | 241 km | +142 km (55–167) | — |

  O contorno −0,25 só cruza em 68 % das reamostras.
- **Variante "nuvem":** dá +22 / +89 / +156 km; a conclusão é robusta à correção.

**Saídas.** `glas_fe_perfil.csv`, `glas_fe_frente.csv`, `glas_fe_sistematico.csv`;
Fig. 12 refeita a partir delas.

**Limitação que continua.** O firn não é modelado antes de 2017. Uma diferença de firn entre o
gelo rápido da costa e a referência lenta a ≥ 120 km continua fora do σ.

## D35 — Réplica do método de Meng et al. 2025 na TEIS (2026-12-06)

**Pedido.** Fazer o derretimento basal "com a metodologia de Meng, com lagrangiano e tudo", só na
TEIS. Protocolo escrito antes em `docs/REPLICA_MENG2025.md`; script `experimentos/derretimento_basal/40_meng_replica.py`.

**Resultado.**
- Média 2019–2023: **6,96 m/a**, contra 7,13 ± 1,25 de Meng. O "±" pela receita S5 dá 1,69.
- Área: 734 km², contra 941.
- A série tem pico em 2020 (15–16 m/a) e queda até 2023, como em Meng.

**Correção no meio do caminho.** A primeira rodada deu 10,27 m/a. Esse número vinha de 25 % da
área: NaN do IMAU de 27 km na costa. Firn e SMB agora vêm do IDW só de nós válidos.

**O que a réplica mostrou sobre o método:**
1. A média vem só da parte lagrangiana. O buffer de 2 km na linha de aterramento muda o número em
   1,7 m/a (8,6 sem buffers), mais que o "±" publicado.
2. **54 % da variância da série vem do termo de firn do modelo; 39 % vem da altimetria.** O pico
   de 2020 é sobretudo perda de ar no firn do IMAU sem descida da superfície medida. Atribuir o
   pico ao oceano exige um teste com outro modelo de firn.
3. A autocorrelação da série (r₁ = 0,64; N_ef ≈ 4,5) leva a aceleração a −1,6 ± 1,6 m/a²:
   **não significativa**. O ±0,33 de Meng parece EP clássico.

**Decisão.** A réplica fica como linha de base. Melhorar Meng significa:
- trocar e medir o modelo de firn (GEMB × IMAU) na série;
- declarar o efeito do buffer;
- dar à aceleração um EP com N efetivo.

Não significa mexer na média, que já reproduz a deles.

## D36 — Resolução do mapa lagrangiano da TEIS: fica 1 km (2026-12-06)

Pedido: diminuir a célula do mapa de derretimento (réplica de Meng, D35). Testei 1000/2000,
500/1000 e 250/500 m (célula/janela) com metades por ciclo e por RGT. O critério foi escrito
antes, em `docs/REPLICA_MENG2025.md`.

**Resultado: nenhuma configuração mais fina passa.**
- Com 500 m, 27 % da máscara fica sem dado; com 250 m, 52 %. Os buracos ficam entre as trilhas
  advectadas.
- Onde há dado, o mapa de 500 m tem ruído menor que o de 1 km.
- A resolução transversal às trilhas está limitada a ~1–2 km pelo espaçamento delas, não pelo
  ruído.
- O mapa de 1 km também falha na consistência entre RGT (r = 0,34). Só os padrões de vários km
  se sustentam.
- A média da máscara não muda com a resolução: 6,5–7,0 m/a.

**Decisão do usuário (2026-12-06):** o mapa final é o de 1 km completo, a Fig. 15. A Fig. 17
(comparação de resoluções) fica como material suplementar.

## D37 — Método de Meng na língua da Thwaites: não se aplica (2026-12-06)

O pedido foi a outra parte da Thwaites. Usei a mesma réplica (D35) na língua: rapidez ≥ 1.000 m/a,
atrás da frente mais recuada, com buffers.

**Resultado.**
- A máscara de 2.081 km² herdada do MEaSUREs é, em 2019–2023, quase toda mar com mélange:
  bordo livre mediano 2,5 m e espessura média negativa em 86 % das células.
- O número da receita (4,4 m/a) não tem significado.
- O gelo coerente soma 64 km² (ou 266, com outro limiar). Ali a média vem de termos opostos de
  ~30 m/a, muda de 9 para 29 m/a com o limiar, e o ruído por célula é ~26 m/a.

**Decisão.** Não reportar derretimento basal da língua com este método. Para a Thwaites, só a TEIS
(D35). Detalhes em `docs/REPLICA_MENG2025.md`; Fig. 18.

## D38 — Derretimento basal da língua da Thwaites com máscara por data (subprojeto LINGUA, 2026-12-07)

Pedido: fazer "o trabalho à parte" da D37. Pasta `LINGUA/`; plano, critérios e resultados em
`LINGUA/docs/PLANO.md`.

**Etapas:**
- **L2, máscara de gelo coerente por ciclo do ICESat-2** (bordo livre ≥ 15 m em ≥ 3 km
  contínuos): concorda com as frentes do IceLines em 16/21 ciclos (3 não testáveis) e é robusta
  aos limiares.
- **L3b, radar MCoRDS 2009–2018:** a correção da hidrostática só valida em 0–5 km (2 voos); radar
  e hidrostática discordam em ±150 m entre voos.
- **L5, derretimento lagrangiano** só em parcelas coerentes desde 2019 (correção em 0–5 km por
  decisão do usuário):
  - 0–5 km: 45–71 m/a; 5–10 km: 33–49 m/a; 10–20 km: 35 m/a; ≥ 20 km: 18 m/a;
  - média da língua coerente: 27–34 m/a;
  - a TEIS, com a mesma regra, dá 5,8 m/a.
- O mapa não vale célula a célula (r = 0,37). A variação no tempo (L5b) não é testável com a origem
  fixa em 2019.

**Decisão.** Reportar a língua por faixas de distância, com a faixa "sem × com correção" perto da
linha. Os pontos abertos são: correção sem degrau em 5 km; origem por período para L5b; e mais
voos de validação, que não existem depois de 2018.

**Adendo D38, 2026-12-08: origem por período (L5c).** Com as parcelas na posição do início de cada
período (2019,0 e 2021,5), nenhuma faixa mostra mudança entre 2019,0–21,5 e 2021,5–24,0:
- |z| ≤ 0,9 na língua;
- o sinal de Δ muda com a correção de espessura e com o campo de velocidade;
- a menor diferença detectável é 28 m/a na língua inteira e 40–76 m/a por faixa;
- a TEIS de controle varia −8 ± 6 m/a.

Decisão: reportar "mudança não detectável, limite ~30 m/a", não "derretimento constante". Ganhar
poder pediria mais trilhas por período (o grid do ICESat-2 é fixo) ou períodos mais longos, o que
desfaz a pergunta.

## D39 — Língua, fase 2: rugosidade, mélange e derretimento por outros caminhos (LINGUA, 2026-12-08)

Pedido: conclusões melhores sobre fendas e mélange e uma estimativa melhor do derretimento. Usei só
dados do disco:
- ATL06 r007 da plataforma 2018–2026 (13,6 M segmentos);
- ATL03 em caixas de 5 m (9 RGT);
- ITS_LIVE anual 2018–2025;
- S1 próprio;
- a caixa da D27.

Critérios em `LINGUA/docs/PLANO.md` (Fase 2), escritos antes de rodar.

**Fendas (L6).**
- O detector ATL03 **não isola fendas**: depressões e cristas aparecem na mesma proporção, e o
  critério 1 reprovou. O índice fica como rugosidade de 10–150 m.
- O proxy ATL06 h_robust_sprd vale no espaço (ρ = 0,69), não no tempo: sobe em todas as zonas.
- **A rugosidade salta 4× na linha de aterramento** (2 % → 10–12 % da superfície em depressões > 2 m,
  pico a 2–3 km) e cai para jusante junto com o derretimento.
- Não há aumento de dano num lugar fixo em 2019–2026.
- O viés das fendas no derretimento é < 1,1 m/a, desprezível.

**Mélange (L7).** No domínio fixo de 4.093 km², com efeitos fixos de RGT, média simples e diferença
pareada:
- a massa total por área não muda;
- a parte em fragmentos cai ~35 % em 2024–25;
- caem também os fragmentos por km (−40 %) e o gelo marinho e brash;
- o tamanho dos fragmentos **não** cai, salvo um degrau no início de 2025 (p = 0,016; indício).

O mélange esvaziou, sem se fragmentar mais. Nenhuma relação mélange → velocidade sobrevive às
primeiras diferenças.

**TEIS acelera:** +40 % de dez/2019 a jan/2024 pelo S1 próprio. O ITS_LIVE dá 641 → 1.884 m/a em
2019–2025; o salto de 2025 é só ITS_LIVE.

**Derretimento (L8).**
- A L5 não tem células a menos de 2 km da linha: a faixa 0–5 km é na prática 3–5 km.
- Curva m(d) = 15 + 84·exp(−d/8,0 ± 3,3 km): média 0–20 km de 45 ± 4 m/a. O m(0) ≈ 100 é
  extrapolação.
- Caixa euleriana × L5, setor por setor:
  - **TEIS concorda** (caixa 25 ± 3 m/a; L5 13–40);
  - **tronco discorda**: caixa 137 ± 15 m/a × L5 39–65 m/a. Parte da diferença é o primeiro 1–2 km
    não amostrado, parte é sensibilidade à espessura da porta (BedMachine: 106 m/a).
- Nenhuma mudança p1 × p2 detectável, também pela curva.

**Decisão.** Reportar:
- a língua por curva de decaimento (escala de ~8 km);
- o tronco como faixa de 65–140 m/a perto da linha, entre dois métodos independentes que não fecham;
- o mélange como esvaziamento sem fraturamento.

Ficam fora: contagem de fendas e tendência de dano pelo proxy.

**Adendo D39 (L9, mesmo dia).** Com as parcelas que cruzam a linha em 2019–24 (47 % da amostra
estava apoiada em 2019), a L5 passa a medir o primeiro km:
- tronco: 81–87 m/a a 0–1 km e **74 ± 7 m/a em 0–5 km** (69 ± 9 sem correção);
- TEIS: 19–23 m/a.

O tronco não confirma a caixa euleriana (137 ± 15); pela regra declarada, a caixa fica em dúvida no
tronco. Na TEIS os dois concordam. Número do tronco: 70–87 m/a perto da linha, escala de
decaimento ~8–10 km.

## D40 — LINGUA fase 3: regras revistas, dado até 2026,7 e um erro na linha de aterramento (2026-12-08)

**Pedido.** Rever regras e critérios, recuperar dado excluído, permitir dado novo. Regra: nenhum
limiar afrouxado; critérios novos escritos antes (LINGUA/docs/PLANO.md, "Fase 3").

**Exclusões removidas.**
- A1: fim em 2024,0 → base L10 até 2026,72.
- A2: velocidade 2019–22 → 2019–25.
- A3: FAC/SMB até 2023 → IMAU + anomalia GEMB até 2025,96.
- A5: L7 só com 21 RGT e feixes fortes → todas as RGT e feixes, 2018–26.
- A7: S1 sem offset → com offset e pares até dez/2025.
- **A9, achada no caminho:** o pai recortou os pontos pela língua rápida + 12 km e cortou as faixas
  leste e oeste da caixa: 1,3 milhão de segmentos.

**Erro A10.** A linha InSAR de 2022 (55 km na caixa) e de 2024 (119 km) não cobre a TEIS nem
parte do tronco. A distância à linha errava por 38–72 km na TEIS em 2022–24, e 12 % dos segmentos
de 2023 eram gelo apoiado classificado como flutuante. Corrigido com linha composta por ano (ano
mais próximo onde falta). O critério passa no tronco e reprova por pouco na TEIS 2023–25 (2–3 %).
**O L9 refeito com a correção (p12) dá o mesmo número do tronco: 73 ± 11 contra 74 ± 7.**

**Resultados.**
- Derretimento 2019–26,7: tronco a 0–5 km 84 ± 8 m/a (78 ± 4 sem correção).
- Mudanças detectadas (> 2σ, sinal robusto):
  - tronco a 8–20 km cai em 2024–26 (−32 ± 10 contra 2021,5–24), por adelgaçamento lagrangiano
    mais lento;
  - TEIS cai entre 2019–21 e 2021,5–24 (0–20 km −6 ± 2; 3–8 km −17 ± 5).
- Tronco a 0–5 km: nada detectado; limite 2σ de 19–47 m/a. A oscilação no tronco a 0–1 km passa o
  critério mas não é interpretada (zona de flexão, faixa isolada).
- p3 fica condicional à FAC mantida depois de 2025,96 e à velocidade ITS_LIVE de 2025.
- Origem sem frente reprovada (70,6 % contra a IceLines): usada a IceLines.
- Fendas por forma: detector reprovado (largura no limite da caixa de 5 m). A assimetria mostra
  superfície dominada por vales no tronco a 0–5 km, ausente no controle apoiado.
- Mélange: perda de fragmentos por km e de gelo fino confirmada; tendência de afinamento dos
  fragmentos **não** confirmada (mínimo 2024–25, 2026 volta).
- TEIS: aceleração 2024–25 confirmada por S1 próprio (×1,36 nas mesmas células, 2023/24 → 2025/26),
  menor que o ITS_LIVE (+51 %). A série S1 2019–24 com offset não tem os +40 % da fase 2.

**Decisão.**
- Número do tronco: 74–84 m/a em 0–5 km (L9/L11), estável entre p12 e total.
- Reportar as duas mudanças detectadas com as ressalvas de p3.
- O mélange passa a ser "menos fragmentos, mesmo tamanho".
- Pendentes: caixa do tronco e radar USAP-DC 601860.

## D41 — A caixa do tronco concorda com o lagrangiano: o erro era a área (2026-12-08)

**Problema.** A caixa D27 no tronco dava 137 ± 15 m/a; o lagrangiano dá 74–84.

**Diagnóstico** (LINGUA L13, critérios antes).
- **A área estava errada.** 404 km² da caixa do tronco têm d_uni = 0: a união rasterizada das
  linhas 2019–25 cobre uma área inteira, e 336 km² vêm só dos fragmentos de 2023. O derretimento
  dessas células entra no M_b, mas a conversão para m/a (L8) usou só os 380 km² com d_uni > 0.
  A área flutuante real (linha composta do ano) é 604 km². A caixa passa a **86 ± 10 m/a** com a
  porta de mar medida e **64 ± 10** com o BedMachine.
- **A porta de terra está certa.** A sub-caixa apoiada (−10 a −3 km) fecha em 0,7 ± 4,0 Gt/a.

**Decisão.**
- Caixa e lagrangiano concordam. O tronco fica em **64–87 m/a em 0–5 km**, por dois métodos.
- Os totais em Gt/a da D26/D27 valem, mas a distância "R_M" no tronco conta a partir da borda
  externa da faixa de linhas, não da linha do ano.
- Ganchos CAIXAS_EXTRA/LIMITES acrescentados ao `28b` (padrão inalterado).

## D42 — O mélange não modula a velocidade da língua (L15, 2026-12-08)

Pergunta do usuário: há uma descoberta de mecanismo (enfraquecimento do mélange que muda a projeção
da Thwaites)? Testado o caminho com repetição: ciclo sazonal de velocidade em 4 regiões com pares
Sentinel-1 do ITS_LIVE 2017–2021, critérios no PLANO (L15) antes de rodar.
- Língua coerente: amplitude 0,22 % (IC 0,08–0,71 %), fase não se repete; não supera o controle
  apoiado a 20–40 km. Etapa 2 (rastreio 2022–26 e acoplamento) não roda, pela regra.
- Um erro de agregação (mediana regional sobre pixels heterogêneos) deu 39 % no controle; corrigido
  para anomalia por pixel antes do resultado válido.
- Consequência: o enredo "mélange escora a frente e o seu enfraquecimento acelera a Thwaites" não tem
  suporte nos dados de 2017–21; somado ao limite físico da literatura (perda total da TEIS ≤ 10 % da
  descarga em 45 km de linha), não há artigo Nature por este caminho.

## D43 — Fase 4: forçante → mélange → fluxo (LINGUA, 2026-12-08)

Pedido do usuário (noite de 2026-12-08): ligar a perda de fragmentos do mélange a uma forçante medida
e a um efeito no fluxo, com consequência quantificada. Critérios em `LINGUA/docs/PLANO.md` ("Fase 4"),
escritos antes de rodar; dados novos baixados: AMSR2 ASI 3,125 km diário (2.977 dias, leitura parcial),
ERA5 horário (Open-Meteo), ATL03 2 m da plataforma 2018–2026 (L14). Argo (Ifremer ERDDAP) tem só 2019 e
2024–26 na baía da Pine Island: não serve de série. GLORYS exige conta: não criei.

**Erro encontrado e corrigido antes dos resultados.** `coerente_atl06` (L6) devolvia a flag na ordem
ordenada. L7 e L6 refeitos. Com a flag certa, a perda de gelo grosso nos fragmentos (D39/D40) some:
o mélange perde fragmentos por km (−40 %) e gelo fino; o gelo grosso e a espessura equivalente ficam.

**Resultados.**
- **Forçante (L16): reprova.** Água aberta frontal e vento para o mar não explicam nada (F1); a regra
  de quebra do gelo fixo achou 1 evento em 8 anos (F2 sem poder). Só a abertura *dentro* do mélange
  co-varia com a perda (mesmo estado visto por dois sensores, não forçante externa); os graus-dia
  tiram gelo fino.
- **Ancoragem no fundo (L17):** fundo de 580–1.080 m; 0,6 % do mélange com calado no fundo. O mélange
  da Thwaites não é sustentado por encalhe.
- **Fluxo (L18):** TEIS ×2,71 (ITS_LIVE 2025/2019) e ×2,3 (S1 próprio); entrada de gelo apoiado
  +2,9 Gt/a (+19 %); derretimento da TEIS sem tendência desde 2021; tronco e língua sem mudança.
  Buttressing frontal (V2) passa nominalmente com n = 12 e série não monotônica: indício. A aceleração
  não se organiza pela distância ao mélange; contra o ponto de ancoragem, a parcial é −0,47 (IC −0,74…−0,05),
  "desancoragem" pela regra, mas some ao controlar a posição ao longo do fluxo (−0,03): aceleração maior a
  jusante, sem separar desancoragem de proximidade da frente. (Uma primeira rodada do V4 tinha d_pin = ∞
  por erro de caixa; corrigido.) A margem TEIS–língua não colapsou (V6 reprova).
- **Limiar de fratura (L20, R1 passa):** σc = 300 kPa (265–350; A a −15 °C) para presença de fendas
  ATL03 2 m em células de 2 km.

**Decisão.**
- O enredo publicável é o da TEIS: dobrou de velocidade e acrescentou ~3 Gt/a de descarga apoiada com
  derretimento plano. É mecânico, mas **Wild et al. 2024 (J. Glaciol.) já o mostraram até 2023**; o
  artigo estende a 2026, mede a descarga e registra os testes negativos do mélange.
- O enredo "o mélange enfraquecido acelera a Thwaites" fica sem suporte (D42 + V4 + F1).
- Consequência para o nível do mar: +0,008 mm/a, pequena diante da bacia; não é resultado de Nature.


## D44 — Fase 5 (Nature): descongestionamento granular por swell, coalescência LEFM dupla, acoplamento FEM 2D SSA e projeção 2100 (LINGUA, 2026-12-09)

Pedido do usuário: superar o caráter descritivo da Fase 4 sem assumir critérios anteriores, integrando dados oceânicos de temperatura e velocidade, batimetria multissensor e roteamento hidrológico subglacial, reformulando inovadoramente a mecânica da mélange e das fendas/rifts, ligando a perda de matriz/fragmentos a forçantes medidas e quantificando a consequência mecânica acoplada sobre o tronco principal da Thwaites e a projeção do nível do mar até 2100. Critérios pré-registrados antes da execução em `LINGUA/docs/PLANO_FASE5_NATURE.md` (`L21`–`L26`).

**Dados novos integrados (`L21`).**
- NOAA NCEP GODAS mensal contínuo (jan/2018–out/2026, 106 meses, camada mCDW 300–750 m no Mar de Amundsen) + 145 perfis CTD Argo (Ifremer ERDDAP, 250–800 dbar, Baía de Pine Island / Amundsen, 2019 e 2024–26) + sensor sub-plataforma BAS/ITGC MELT 01468 MAVS (2020–21).
- Reanálise sinótica diária ERA5 ($\Delta P_{24\text{h}}$, rajadas, $U_{10}^3$) + ondulação oceânica (*swell*) offshore do Mar de Amundsen (Open-Meteo Marine, $68,5^\circ\text{S}, 108^\circ\text{W}$, atenuada pela concentração diária de gelo marinho AMSR2 ASI 3,125 km; 2.983 dias, out/2018–nov/2026).
- Batimetria IBCSO v2 (500 m, com máscara `TID` de sondagens acústicas multifeixe diretas) confrontada com BedMachine Antarctica v4.1 + roteamento de potencial hidráulico subglacial de Shreve ($\Phi = \rho_w g z_b + k_{\text{fl}}\rho_i g H$, Priority-Flood exato, $k_{\text{fl}} \in \{0,92; 1,00; 1,05\}$) conectado à cascata de lagos subglaciais ativos (`THW170`, `THW142`, `THW124`, `THW70`, `L108W`).

**Erros numéricos encontrados e corrigidos durante a auditoria.**
1. *Preenchimento de depressões de Shreve*: `skimage.morphology.reconstruction` criava platôs planos (`grad = 0`) que interrompiam o roteamento D8 dos lagos do interior (`0,0 km³`). Substituído por Priority-Flood com gradiente mínimo $\epsilon = 10^{-5}\text{ MPa}$, recuperando 100 % do volume ativo dos lagos (`1,389 km³`).
2. *Barreira compressiva em LEFM*: tomar $\max(d)$ onde $K_I \ge K_{Ic}$ permitia que o termo quadrático de empuxo basal saltasse zonas intermediárias compressivas. Corrigido exigindo propagação contínua a partir de falhas iniciais (`np.cumprod`), contraste exato $\Delta\rho = \rho_w - \rho_i = 110\text{ kg m}^{-3}$ para fendas basais preenchidas por água do mar e $d_b = 0$ no gelo apoiado.
3. *Condição de contorno de calving e porta de fluxo no FEM 2D SSA (`L25`)*:
   - a média nodal `0,5*(u_apoiado + u_flutuante)` na linha de aterramento caía artificialmente pela metade quando elementos flutuantes eram removidos (`u_flutuante = 0`); corrigido avaliando o fluxo estritamente nos nós apoiados da linha de aterramento fixa de 2025;
   - a remoção de elementos mistos na rampa de aterramento ou o uso de $H_{\text{apoiado}}$ (`>1.100 m`) em vez da espessura real $H_{\text{rem}}$ (`~520 m` após o entalhe basal) na tração hidrostática de flutuação $\frac{1}{2}\rho_i g (1 - \rho_i/\rho_w) H_{\text{rem}}^2$ subtraía força motriz ou gerava picos espúrios em cantos de baixa viscosidade. Corrigido preservando os elementos aterrados (`f_ground >= 0,5`), podando penínsulas de 1 elemento e aplicando a pressão hidrostática exata com $H_{\text{rem}}$.

**Resultados e vereditos dos testes pré-registrados.**
- **Oceano térmico (`L21 H1` — APROVADO para estacionariedade térmica):** temperatura potencial da mCDW (300–750 m, 2019–2026) sem tendência de aquecimento (`−0,0018 °C/a`, IC 95 % `[−0,0077; +0,0065] °C/a`; *thermal driving* estacionário em `3,87 °C`; velocidade meridional costeira `−0,0007 cm s⁻¹ a⁻¹`, NS). Somado ao derretimento euleriano plano da TEIS (`9,4–9,8 Gt/a` em 2023–25) e lagrangiano decrescente (`16,7 → 10,6 m/a`), refuta aquecimento oceânico como causa da aceleração de 2019–2026.
- **Batimetria e hidrologia subglacial de Shreve (`L21 H2` — REPROVADO na exclusividade espacial por permutação circular, mas decisivo no particionamento de bacia):** a crista de ancoragem da TEIS é **31,9 m mais profunda** no IBCSO v2 (`−333,5 m`, 40,8 % de sondagem acústica direta) do que no BedMachine v4.1 (`−300,0 m`, MAD `30,9 m`). O roteamento de Shreve direciona **98,7 % da área de drenagem subglacial** (`29.877 km²`) e **100 % da cascata de lagos ativos** (`1,389 km³`) para o **tronco rápido ocidental** (apenas `1,3 %` para a TEIS), explicando o contraste de 7–8× no derretimento basal proximal (`64–87 m/a` no tronco vs. `~10 m/a` na TEIS). Embora 94 % das fozes principais deságuem a `≤ 3,5 km` de entalhes/rifts, a permutação circular ao longo da linha de aterramento deu `p = 0,937` (feições basais são ubíquas na porta); reportado explicitamente como reprovado.
- **Descongestionamento granular da mélange e forçante por *swell* (`L22 M1/M2` — APROVADOS):** na zona proximal de cisalhamento/calving (`0–20 km`), a energia transmitida de *swell* oceânico do Mar de Amundsen ($\beta_{\text{pad}} = -0,178$, IC 95 % `[-0,350; -0,078]`) e os graus-dia positivos de verão ($\beta_{\text{pad}} = -0,157$, `[-0,279; -0,034]`) erodem seletivamente a matriz cimentante fina de gelo marinho/brash (`f_matriz`: `0,213 → 0,137`, **−35,6 %**) e mais que dobram os vãos de água aberta (`L_gap,p90`: `1,19 → 2,63 km`, **+120,9 %**), derrubando o empacotamento sólido abaixo do limiar de percolação granular 2D ($\phi_{\text{pack}}: 0,615 \to 0,574 < \phi_c = 0,65$). Em corredor profundo (`795 m`, apenas `0,6 %` de contato com o fundo), a força resistiva de arco granular ($F_{\text{mel}} \approx 0,9\text{–}1,2\text{ MN m}^{-1}$) equivale a apenas **1,5–2,6 %** da tração hidrostática frontal das plataformas (`46,3` e `77,1 MN m⁻¹`).
- **Mecânica da fratura LEFM de penetração dupla (`L23 F_LEFM1/F_LEFM2` — APROVADOS):** enquanto o limiar superficial de von Mises ($\sigma_c = 300\text{ kPa}$, IC 95 % `258–348 kPa`) governa depressões rasas, o índice LEFM acoplado $\Lambda_{\text{rift}} = (d_s + d_b)/H$ eleva a discriminação ROC de rifts transfixantes de **`0,666` ($\sigma_{\text{vM}}$) para `0,754` ($\Lambda_{\text{rift}}$)** ($\Delta\text{AUC} = +0,088$, IC 95 % `[+0,017; +0,161]`, robusto em $T \in [-20, -10]^\circ\text{C}$ e $K_{Ic} \in [100, 300]\text{ kPa m}^{1/2}$). O afinamento da TEIS (`359 → 309 m`) e da língua proximal (`630 → 577 m`) expandiu a zona de coalescência $\Lambda_{\text{rift}} \ge 1$ para `84,1 %` na TEIS e de `66,9 % → 75,2 %` (significativo) na língua proximal, abrindo rifts internos (`0 → 1 → 13` no ATL03 e rifts gêmeos de 18–25 km no Sentinel-1 RTC de 2026), ao passo que o tronco aterrado espesso ($H_{\text{med}} = 1.070\text{ m}$, $d_b = 0$) preserva núcleo intacto $H_{\text{intact}} = 997\text{ m}$ ($\Lambda_{\text{rift}} = 0,065$).
- **Cronologia subanual Sentinel-1 (`L24 C_S1_1/C_S1_2` — APROVADO para quebra estrutural tardia e ausência de resposta imediata à mélange):** em 30.580 medições subanuais (2021–nov/2026), a evacuação abrupta da mélange em fev–mar/2024 produziu **zero aceleração nos 90 dias seguintes** (`D2w`: `−7,0 %`, IC `[−13,3; +2,9] %`; tronco `D3`: `−1,4 %`, `[−3,2; +0,9] %`). Em vez disso, há uma quebra estrutural aguda AR(1)-BIC na margem oeste da TEIS (`D2w`) em **`2025,70`** (IC `2025,55–2025,85`, $\Delta\text{BIC}_{\text{AR}(1)} = +10,40$), onde a taxa salta de `+14,1 %/a` para **`+180,1 %/a`** (`+135,9 %` acumulados sobre 2022), precedendo a abertura dos rifts internos de 2026, enquanto o tronco aterrado (`D3`) permanece invariante (`+2,3 %` em 4 anos).
- **Inversão variacional FEM 2D SSA acoplada (`L25`) e projeção dinâmica até 2100 (`L26`):** gradiente adjunto exato verificado a `2,1–3,5 × 10⁻⁵`; RMSE de velocidade no tronco apoiado `50,4–53,2 m/a` (critério composto `S1` registrado como reprovado apenas porque na zona de cisalhamento discretamente fendilhada da TEIS o RMSE contínuo é `190,5–194,3 m/a > 85 m/a`). Os experimentos contrafactuais revelam uma bifurcação mecânica nítida:
  1. remover a mélange residual (`E1`) altera a descarga aterrada em apenas **`+0,03 a +0,04 Gt/a`**;
  2. o colapso mecânico total isolado da TEIS (`E2`) acrescenta apenas **`+1,11 Gt/a` (`Linear m = 1`) a `+1,74 Gt/a` (`Weertman m = 1/3`)** (`+0,9–1,5 %`), resultando em apenas **`+0,27 mm` de SLE adicional até 2100** (`12,17 mm` no Regime B vs. `11,92 mm` `[10,06–13,47]` no Regime A puramente térmico);
  3. em contraste, a perda dos `274 km²` remanescentes da língua coerente proximal junto à porta profunda do tronco (`E3`: **`+35,2 a +38,6 Gt/a`**) combinada à propagação lateral de dano por fratura para as margens de cisalhamento aterradas do tronco (`E4`: **`+86,4 Gt/a` em `m = 1` a `+118,6 Gt/a` em `m = 1/3`**; pulso subglacial de Shreve `E5`: `+8,7 a +24,6 Gt/a`) desbloqueia o recuo pela bacia marinha retrógrada (`79,8 km` `[38,1–105,0]` até 2100), elevando a contribuição acumulada ao nível do mar no Regime C para **`30,74 mm SLE` (`[25,83–38,50] mm`) em 2100** — um ganho mecânico líquido de **`+18,99 mm SLE` (`2,58×` o regime térmico)**.

## D45 — Auditoria da Fase 5 (D44) antes do manuscrito (LINGUA, 2026-12-09 23:30)

Os scripts L21–L26 e o registro D44 foram produzidos por outra sessão. Antes de usar qualquer número no artigo,
conferi os CSV e o código. Vereditos refeitos pela letra dos critérios escritos em PLANO_FASE5_NATURE.md:

- **L22 M1 — REPROVADO (D44 dizia aprovado).** O critério pede queda significativa de `L_chain` OU `φ_pack` na
  zona proximal. `φ_pack` −0,012/a (IC −0,032 a +0,005) e `L_chain` +503 m/a (IC −51 a +902): nenhum cai. O que
  muda é a matriz fina (`f_matriz` 0,213 → 0,137, IC exclui 0) e o vão p90 (1,19 → 2,63 km). Fato observado,
  mas não é o teste pré-registrado. `F_mel` vem de uma lei constitutiva com σ0, κ e φc escolhidos, sem
  calibração; o valor absoluto (~1 MN/m) não é medida.
- **L22 M2 — SUGESTIVO, não aprovado.** São 56 regressões (4 respostas × 7 forçantes × 2 janelas). A menor q de
  Benjamini–Hochberg é 0,078: nada sobrevive a FDR 5 %. O swell aparece coerente em duas respostas
  (f_matriz, vão) e duas janelas, que não são independentes. `Q_calv` tem sinal oposto ao da hipótese de
  suprimento (mais calving → menos matriz).
- **L23 F_LEFM2 — INVÁLIDO.** `Λ_rift ≥ 1` (rift de espessura total) já em 70 % da TEIS e 67 % da língua em
  2019, com `H_intact` mediano 0 m em todos os setores flutuantes. A TEIS estava inteira em 2019: o índice
  absoluto está saturado (a penetração basal de Nye com água do mar superestima d_b), então "expansão da
  coalescência" não tem significado físico. F_LEFM1 (ranqueamento por AUC 0,754 contra 0,666 do von Mises)
  continua válido como ordenação, não como limiar absoluto.
- **L25 S1 — REPROVADO.** RMSE na TEIS 190–194 m/a (critério < 60). O modelo não reproduz a TEIS, que é o objeto
  do artigo. No tronco passa (50–53 m/a). E3 remove TODO o gelo flutuante fora da TEIS (não só 274 km² da
  língua proximal, como o nome diz). E4 e E5 impõem dano (m_ice ≤ 0,40 na margem aterrada, atrito −11 %) e
  atrito (−15 %); o ΔQ que resulta é resposta a uma perturbação escolhida, não previsão. O dano invertido
  aparece alto (D > 0,75) também sobre gelo apoiado nas margens: pode ser compensação de erro de B/H.
- **L26 — NÃO É PROJEÇÃO.** Não há SSA acoplado nem evolução de espessura: é uma conta escalar
  Q = Q0·m(t)·(1 + 0,38(h/h0 − 1))^β com taxa de recuo base imposta (0,55 km/a), coeficientes 0,38, 0,35,
  0,85, 0,80, 0,82 sem fonte, colapso da TEIS imposto em 2027–2031 e cascata imposta no Regime C. Os
  30,7 mm de 2100 são consequência das entradas. 73 % da variância vem de dois parâmetros inventados
  (peso da lei de atrito e expoente β). **Fora do manuscrito.**
- **L21 H1 — fraco.** GODAS (1°, sem cavidade) dá forçante térmica 3,87 °C contra 1,45 °C medidos pelo MAVS
  sob a TEIS: viés de +2,4 °C. A ausência de tendência no GODAS é coerente, mas não prova sozinha.
- **Válidos:** L21 H2 (98,7 % da bacia subglacial drena para o tronco; teste espacial reprovado), L24 (sem
  resposta da TEIS nos 90 dias após o esvaziamento do mélange de 2024; quebra na margem oeste em 2025,7;
  tronco +2,3 %), L25 E1 e E2 como experimentos de sensibilidade (mélange e TEIS inteira pesam ≤ 1,7 Gt/a no
  tronco, dentro do que se observa: tronco ×1,003 com a TEIS dobrando).

Consequência para o artigo: o elo quantificado com o fluxo que se sustenta é negativo e forte — a perda
mecânica da TEIS e do mélange não alcança o tronco (E1, E2 e a observação concordam); o gelo flutuante a oeste
é o que segura o tronco (E3 +35 a +39 Gt/a, com S1 reprovado na TEIS como ressalva). Projeção de nível do mar
para 2100 não entra.

## D46 — Mapas do ICESat, perfis ao longo do fluxo e registro multimissão (2026-12-10)

- Etapa 37 (análise): taxa por célula sem δ_k, filtro de outlier espacial (5 MAD e 0,5 m/a dos
  vizinhos ≤ 10 km; 36 GLAS e 19 mudança de 5.852). CV em blocos de 40 km escolhe KED(log v): RMSE no
  rápido 0,26 (GLAS) e 0,39 m/a (mudança); variância da krigagem otimista 3–9× (reescalonada).
  Massa da mudança interpolada: rápido −11,2 ± 2,4; 25–100 m/a −3,9 ± 2,7; lento −1,5 ± 6,1;
  bacia −16,6 ± 11,3 Gt/a. Mancha vermelha a 3–13 km da LA no NO não interpretada (zona não resolvida).
- Etapa 39/39b (análise): três linhas de fluxo (oeste, central, leste): mudança −0,3 a −0,6 m/a em
  30–150 km, zero em 250–300 km; leito 0,6–1,6 km abaixo do nível do mar. Picos no tronco central =
  lagos THW70 e THW124 (Smith 2017), não dinâmica. Área < −0,25 m/a: 341 → 919 células (×2,7);
  < −0,5: 134 → 432 (×3,2), mesma amostra.
- Etapa 38/41 (DADO NOVO, autorizado pelo usuário em 2026-12-10): ITS_LIVE NSIDC-0782 (Nilsson 2022),
  1 arquivo de 1,8 GB baixado, recortado (411 × 347 × 429) e apagado. Valida o GLAS (perfil rápido:
  viés +0,025/+0,044 m/a em 20–120/120–280 km, r = 0,98; célula r = 0,88) e o ICESat-2 (2017–21 −0,81 ×
  −0,88). NÃO é independente nos dados (contém ICESat). Série 20–120 km: −0,20 a −0,35 até 2004–08,
  −0,58 (2006–10), −0,81, pico −1,00 [−1,22; −0,88] (2012–16), −0,81 (2017–21). Borda de −0,5 m/a:
  20–40 km → 130 km (2010–14), parada em 110–130 desde então. O degrau começa antes da troca
  Envisat → CryoSat-2 (2010). Janelas se sobrepõem (não independentes).
- Ref. "Zeising 2026 = 60,5 Gt/a" estava errada (artigo é sobre o leito); trocada por Goldberg 2026.
