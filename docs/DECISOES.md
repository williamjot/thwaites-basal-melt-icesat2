# Registro de decisões — thwaites-basal-melt-icesat2

Cada entrada: o que foi decidido, por quem, e a evidência. Nada aqui é herdado do artigo de 2026.

## Onde estão as decisões

- **Registro do irmão.** As decisões do projeto compartilhado (afinamento dinâmico, balanço de massa,
  Snakefile, auditorias) estão em `docs/DECISOES.md` do repositório `thwaites-dynamic-thinning`, que hoje
  vai até a D55.
- **Arquivo.** Até a D46 este arquivo era cópia do registro compartilhado (estado de 2026-12-10, também
  copiado em `thwaites-melange-crevasses`). A cópia, sem as D35–D41, está em
  `arquivo/docs/decisions_compartilhado_ate_D46.md`. As D42–D46 tratam da mélange e do resto do projeto.
- **Aqui ficam** as D35–D41, que são do derretimento basal da TEIS e da língua (abaixo, inalteradas).

## Regra de numeração

Novas entradas deste repositório começam em **D56**, para não colidir com as D47–D55 do irmão (D47
Snakefile, D48 Tabela S1, D49 metodologia, D50 auditoria, D51 dados novos, D52 ScientistTwo, D53
arquivamento, D54 documentação, D55 tabelas). Cada entrada nova diz o que mudou, por quê e como foi
conferido. A D53 do irmão (arquivamento que moveu os scripts lidos por L03 e L13) não tem entrada aqui; o
efeito dela é a cópia do código versionada em `src/derretimento_basal/` (tarefa E1).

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

## D56 — Reorganização no modelo do repositório irmão (2026-12-15)

**Pedido do autor.** Mesma organização de scripts, nomes, pastas, cadernos e roteiro do
`thwaites-dynamic-thinning`, inclusive no site (GitHub Pages). Branch `reorganizar-como-irmao`.

**O que mudou** (só organização; nenhum método, parâmetro ou critério):
- `workflow/` → `scripts/{preparo,erro_hidrostatico,derretimento}/`; L08 e L13 →
  `analises/verificacao_independente/`; L90 → `figuras/dados/`.
- Fim do `load_step`: as funções que uma etapa pegava de outra foram para
  `src/derretimento_basal/{geometria,espessura,forcantes,derretimento}/`, com o corpo inalterado
  (tabela em `docs/MAPA_ETAPAS.md`). Nenhum script importa outro nem mexe no `sys.path`.
- Parâmetros em `config/{preparo,erro_hidrostatico,derretimento,verificacao_independente}.yaml`,
  lidos por `config.parametros`; `paths.py` → `caminhos.py`, `config/paths.yaml` →
  `config/caminhos.yaml` (o antigo ainda é lido); `pyproject.toml` para `pip install -e .`.
- `Snakefile` no formato do irmão (ETAPAS, marcas em `logs/etapas/`, alvos `analises`, `figuras`,
  `tudo`) e `scripts/marcar_etapas_feitas.py`.
- `results/` → `outputs/` (`tables/`, `figures/{dados,artigo,relatorio}/`); `figures/` → `figuras/`
  (figuras do artigo `figN_*.R` gravando `FigN.pdf`); `Report/` → `docs/relatorio/`;
  `resources/` → `recursos/`; `results/arquivo/` e `docs/arquivo/` → `arquivo/`;
  `decisions.md` → `DECISOES.md`; `preregistration.md` → `PRE_REGISTRO.md`.
- README em português com resumo em inglês; `AGENTS.md`, métodos, relatório, cadernos e site
  apontam para os caminhos novos. Os nomes das tabelas (`L5_faixas.csv`…) não mudaram.

**Duas trocas em tempo de execução ficaram explícitas.** O `L10.usar_linha_composta()`, que L11
usava para trocar `L5.distancia_por_ano`, virou chamada direta a `distancia_composta`. O
`L2.CONFIGS = [...]` antes de `classificar` virou argumento. A troca do campo de velocidade de
`metodo_meng2025` ficou (`forcantes.velocidade.usar_velocidade`), porque o código copiado de Meng
lê o global do próprio módulo e não pode mudar (hash AST).

**Como foi conferido** (sem os dados, a cadeia não pôde rodar aqui): AST de cada função antiga
igual à nova fora docstrings e nomes trocados (75 funções); 29 constantes do `config/` e da
biblioteca iguais às antigas em valor e tipo; hashes AST das cópias do irmão iguais (Python 3.10);
`pytest` (organização, 782 conferências número × tabela); todos os scripts importam; os oito
cadernos rodam com `../outputs/tables`; `desenhar_figuras_relatorio.py` roda. **Falta:** rodar a
cadeia com os dados e conferir que `git diff --stat outputs/tables` sai vazio.

## D57 — Os cadernos passam a ser publicados no portal thwaites-notebooks (2026-12-15)

**O que mudou** (só publicação; nenhum caderno, método, parâmetro ou resultado):
- O site próprio deste repositório (Sphinx em `docs/source/`, `docs/requirements.txt`) foi
  retirado. Os cadernos 00–07, a trilha de estudo, as soluções e o mapa das etapas passam a ser
  publicados na seção "Derretimento basal" do portal
  https://williamjot.github.io/thwaites-notebooks/derretimento_basal/, o mesmo portal que publica os
  cadernos do `thwaites-dynamic-thinning`. O portal também mostra cada script e cada módulo de
  `src/derretimento_basal/` como caderno de leitura, uma célula por função, e a tabela das etapas
  tirada do `Snakefile`.
- **O portal não guarda cópia.** A cada build ele lê este repositório (`notebooks/`, `scripts/`,
  `analises/`, `figuras/`, `src/`, `docs/MAPA_ETAPAS.md`, `Snakefile`); um teste de lá confere que
  o código de cada caderno de leitura tem a mesma árvore sintática do arquivo daqui. Caderno se
  corrige aqui, nunca no portal.
- O endereço antigo (https://williamjot.github.io/thwaites-basal-melt-icesat2/) continua de pé:
  `docs/redirecionar_site.py` gera uma página por página antiga, que redireciona para a
  equivalente no portal, e o `.github/workflows/docs.yml` publica essas páginas.
- `.github/workflows/avisar_portal.yml` pede um build ao portal quando algo que ele lê muda aqui.
  Precisa do segredo `PORTAL_TOKEN` no GitHub (nunca no git); sem ele não faz nada, e o portal
  pega a mudança no build diário.

**Por quê.** Os dois repositórios tratam do mesmo sistema e o irmão já publica no portal; dois
sites com o mesmo tema e estilos diferentes dividiam o leitor. Ler a fonte a cada build, em vez de
copiar, evita a deriva que já aconteceu no portal com os cadernos do irmão: as seções "Simulação
com dados reais" foram escritas só lá e não existem na origem.

**Como foi conferido.** O portal compila com aviso tratado como erro; nenhum link interno
quebrado; os 12 cadernos copiados são idênticos byte a byte aos daqui; os 29 arquivos `.py` viram
cadernos com a mesma árvore sintática (Python 3.10 e 3.14). As páginas de redirecionamento cobrem
todas as páginas que o site antigo gerava.

## D58 — Cadernos 08–11, figuras novas e teste de execução dos cadernos (2026-12-15)

**O que mudou** (só cadernos e testes; nenhum script, parâmetro ou tabela):
- Quatro cadernos novos para as etapas que não tinham caderno: `08_base_atl06_e_espessura`
  (`montar_base_atl06`, `montar_base_espessura`), `09_parcelas_que_cruzam_a_linha`
  (`cruzar_linha_aterramento`), `10_curva_m_de_d` (curva de `comparar_metodos_derretimento`) e
  `11_derretimento_por_periodo` (`estimar_derretimento_origem_periodo`,
  `estimar_derretimento_por_periodo`). Cada um ensina com dados sintéticos e termina nas tabelas
  de `outputs/tables/`.
- Figuras novas nos cadernos 00–07 e na trilha de estudo (soluções incluídas). Os identificadores
  L02…L13 saíram da prosa dos cadernos; ficam nos nomes das tabelas, que não mudaram.
- Caderno 04: o texto dizia que `Velocidade` usa o ITS_LIVE "2019–2022, em 480 m"; o código lê
  `velocity_itslive_annual.nc`, de 120 m, 2019-01-01 a 2025-01-01. O texto foi corrigido.
- `tests/test_cadernos.py` executa cada caderno contra `outputs/tables` (em memória, sem regravar)
  e `.github/workflows/testes.yml` roda o `pytest` inteiro em todo push e pull request.

**Por quê.** O site do portal mostra as saídas gravadas e não executa nada: sem o teste, um caderno
quebrado por mudança de tabela continuaria publicado com saída antiga. Os cadernos novos cobrem as
etapas que só eram explicadas no relatório.

**O que os cadernos novos relatam sem corrigir** (regra 3.1):
- `L10_consistencia.csv`: a conferência 1 da base de espessura **reprova** (`L10_1_passa = False`;
  13,5 % das passagens com diferença de contagem ≤ 2 %, contra o critério de 95 %). Caderno 08.
- `L9_0a5km.csv`: o σ de 0–5 km soma em quadratura os σ das faixas (supõe faixas independentes) e,
  na TEIS, pula a faixa 2–3 km, cujo σ é NaN porque as 7 células dela vêm de um só grupo de
  trilhas. O σ da TEIS sai subestimado. Caderno 09. Decisão pendente do autor.

**Como foi conferido.** Os 16 cadernos rodam do começo ao fim com `../outputs/tables`; as saídas de
texto são iguais, número a número, às da versão escrita antes da D56 (só mudam nomes de coluna e de
tabela); `pytest` passa (889, mais os 35 xfail já registrados).


**Portal.** O portal `thwaites-notebooks` passou a ter as duas seções com as mesmas partes
(`cadernos/`, `estudo/`, `cadeia_scripts/`, `referencia/`). `docs/redirecionar_site.py` aponta agora
para esses caminhos; os 20 endereços do site antigo caem em páginas que existem no build do portal.
