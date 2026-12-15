# Memorandos das decisões científicas abertas (tarefa M3, 2026-12-14)

> **Caminhos antigos.** Este documento é anterior à reorganização de 2026-12-15 (D56) e cita os
> caminhos da época: `workflow/` (hoje `scripts/` e `analises/`), `results/` (`outputs/`),
> `Report/` (`docs/relatorio/`), `figures/` (`figuras/`), `docs/decisions.md` (`docs/DECISOES.md`) e
> `docs/preregistration.md` (`docs/PRE_REGISTRO.md`). A correspondência de cada script está em
> `docs/MAPA_ETAPAS.md`. O texto abaixo não foi alterado.

Classe **(a)**: análise sobre tabelas já versionadas. Nenhum arquivo de `results/`, `Report/`,
`docs/` (fora este), `workflow/`, `notebooks/` ou `tests/` foi alterado. **Este documento não
decide nada**: cada memorando traz o estado atual, os dados, o risco e as opções. A decisão é do
autor (regra 3.4 do `AGENTS.md`).

Fontes lidas: `AGENTS.md`; os insumos da Fase 1, que são a I2c (seção 7, candidatos M3-a…M3-i), a
revisão G-I2c do Gemini (que **prevalece** onde diverge da I2c), a I2b (M3-j) e a I2a; os CSVs de
`results/tables/` citados em cada memorando; os trechos de `README.md`, `docs/preregistration.md`,
`docs/metodos/metodos.md`, `Report/relatorio.tex` e `docs/decisions.md`; e, para conferir o que os
CSVs significam, `workflow/03_basal_melt/L11_melt_by_period.py`.

Convenções:
- Abreviações dos arquivos de texto: `PRE` = `docs/preregistration.md`, `MET` =
  `docs/metodos/metodos.md`, `REL` = `Report/relatorio.tex`, `DEC` = `docs/decisions.md`. "Linha N"
  é a linha física do arquivo no commit `7060174`. Esses quatro arquivos e o `README.md` são
  idênticos aos de `d19b8cc`, o commit auditado pela Fase 1.
- Todo número vem de um CSV de `results/tables/` (nome, coluna e filtro indicados), relido com
  Python (pandas, scipy) nesta tarefa. **(derivado)** marca um valor calculado aqui a partir
  desses CSVs, com a fórmula ao lado; ele não está gravado em nenhuma tabela.
- Filtro-padrão do L11, salvo indicação: `correcao == "com"`, `div == "p"` (divergência do período).
- Conversão da caixa para m/a **(derivado)**: m = M_b[Gt/a]·10¹² / (917 · Ā · 10⁶), com Ā = média
  de `L13_T1_area.csv:area_flut_km2` (anos 2019–2025) = 603,54 km².
- Estado do `pytest` antes deste documento: `PYTHONDONTWRITEBYTECODE=1 pytest -q -p no:cacheprovider
  tests` → **4 passam**, sem xfail.
- Fora do escopo: as referências bibliográficas (adiadas pelo autor), inclusive os "~50 m/a" de
  modelos oceânicos (`REL:324`).
- Revisão G-M3 (Gemini, APROVADO COM RESSALVAS) aplicada num segundo commit: um valor corrigido
  (M3-e), um escopo corrigido (M3-f), dez citações corrigidas, opções e efeitos acrescentados
  (M3-a, b, c, d, e, f, g, h, i, j) e um memorando novo no bloco 2 (fração coerente da língua).
  Os números citados de `results/figure_data/` estão marcados como tal: esses CSVs não têm script
  produtor (`README.md:133`).

---

## Bloco 1 — Decisões científicas abertas

### M3-a — A mudança no tronco a 8–20 km (p3 − p2 = −32 ± 10) e o critério L11-1

**O que está escrito hoje**
- `README.md:94`: "| Change detected: trunk 8–20 km, 2024–26 minus 2021.5–24 | −32 ± 10 | L11 |".
- `REL:27` (resumo): "Duas mudanças entre períodos passam no critério de detecção: uma queda de
  32\,$\pm$\,10\,\ma{} no tronco a 8--20\,km (2024--26 contra 2021,5--24)".
- `REL:285`: "\textbf{Tronco, 8--20\,km, p3 $-$ p2: $-$32\,$\pm$\,10\,\ma{}} ($z = -3{,}3$)".
- `MET:311`: "Tronco 8–20 km, p3 − p2 = −32 ± 10 m/a (z = −3,3); também p3 − p1 = −19 ± 9."
  `MET:362`: "| mudança tronco 8–20 km, p3 − p2 | −32 ± 10 m/a | `melt_by_period.py` |".
- `PRE:682–683`: "**Tronco 8–20 km, p3 − p2: −32 ± 10 m/a (z = −3,3)**; p3 − p1: −19 ± 9 (z = −2,1); 8–12 km
  p3 − p2: −23 ± 4 (z = −5,2)."
- `DEC:1017`: "tronco a 8–20 km cai em 2024–26 (−32 ± 10 contra 2021,5–24)".
- Os critérios: `PRE:586`, "**L11-1 (faixa medida).** Como L9: ≥ 10 células e σ_jk < 50 % de m."
  (`PRE:480`: "Uma faixa só conta com ≥ 10 células nas duas durações e σ_jk < 50 % do valor.");
  `PRE:587–589`, "**L11-2 (mudança detectável).** … Mudança detectada se \|Δ\| > 2σ_Δ **e** o sinal se
  mantém com e sem a correção do L3b **e** com a divergência fixa".
- Nenhum desses textos diz que a faixa de p3 tem `medida = False`.

**O que os dados mostram**

`L11_faixas.csv` (filtro-padrão, `setor == "tronco"`; colunas `n_cel`, `m`, `sig_jk`, `medida`):

| período | faixa | n_cel | m (m/a) | σ_jk | σ_jk/\|m\| (derivado) | medida |
|---|---|---|---|---|---|---|
| p2 | 8–20 km | 76 | 47,82 | 8,80 | 18,4 % | True |
| p3 | 8–20 km | 129 | 15,54 | 9,38 | **60,4 %** | **False** |
| p2 | 8–12 km | 45 | 39,85 | 9,36 | 23,5 % | True |
| p3 | 8–12 km | 73 | 17,30 | 8,03 | 46,4 % | True |
| p2 | 12–20 km | 31 | 59,40 | (vazio) | — | False |
| p3 | 12–20 km | 56 | 13,25 | 16,77 | 126,6 % | False |
| p3c | 8–20 km | 33 | 9,62 | 2,65 | 27,5 % | True |

`L11_delta.csv` (`par == "p3−p2"`, `setor == "tronco"`; colunas `delta`, `sig_delta`, `z`,
`sinal_robusto`, `detectada`), nas quatro variantes que o critério L11-2 exige:

| faixa | com, p | com, f | sem, p | sem, f | detectada (com, p) |
|---|---|---|---|---|---|
| 8–20 km | −32,28 ± 9,90 (z −3,26) | −30,09 ± 6,07 (z −4,96) | −30,13 ± 11,16 (z −2,70) | −28,03 ± 7,53 (z −3,72) | True |
| 8–12 km | −22,55 ± 4,37 (z −5,16) | −20,15 ± 5,50 (z −3,66) | −18,74 ± 4,70 (z −3,98) | −16,50 ± 5,11 (z −3,23) | True |
| 12–20 km | −46,15 (σ vazio) | −44,21 (σ vazio) | −46,15 (σ vazio) | −44,21 (σ vazio) | False |

- p3 − p1, 8–20 km (com, p): −18,92 ± 8,89, z −2,13, `detectada = True`; a faixa de p3 é a mesma
  com `medida = False`.
- p bicaudal sob t de Student com 4 g.l. (o σ_Δ é jackknife pareado de G = 5 grupos de RGT,
  `L11_melt_by_period.py:32,272–282`) **(derivado**, `2·scipy.stats.t.sf(|z|, 4)`**)**: 8–20 km
  z −3,26 → p = 0,031; 8–12 km z −5,16 → p = 0,0067; p3 − p1 8–20 km z −2,13 → p = 0,100.
- Sensibilidade ao firn só do GEMB (`L11_faixas.csv`, `correcao == "facg"`, sem σ): p3 8–20 km =
  14,52, contra 15,54 com a FAC emendada.
- **Defesa técnica (G-I2c, seção b, DIV-04), reconferida aqui:**
  1. O `medida = False` de p3 em 8–20 km vem só do denominador. A amostra de p3 é maior (129 contra
     76 células), e o σ absoluto quase não muda (9,38 contra 8,80). A razão passa de 50 % porque m
     caiu de 47,8 para 15,5. Um limiar relativo (σ/\|m\| < 50 %) nunca declara "medida" uma faixa cujo
     derretimento caia para perto de zero, mesmo com erro absoluto estável.
  2. A subfaixa **8–12 km passa em L11-1 nos dois períodos** (23,5 % e 46,4 %) e em L11-2 nas quatro
     variantes. Com z = −5,16 ela passa também o limiar t₄ (ver M3-b). O texto já a cita (`PRE:682`;
     `REL:296`).
  3. Pela letra, L11-2 não condiciona a detecção a `medida = True`, e o código
     (`L11_melt_by_period.py:288`) aplica L11-2 assim.
- Contraponto, também objetivo: o limiar relativo de L11-1 foi pré-registrado. Chamá-lo de
  defeituoso depois de ver que ele reprova a faixa de manchete é, em si, uma mudança de critério
  depois do resultado. A subfaixa 8–12 km não foi designada antes como a faixa de teste. E o p3 vem
  de um período condicional (M3-h).
- Sobre o p2 em 12–20 km (31 células, `sig_jk` vazio): o σ fica vazio porque `jk()`
  (`L11_melt_by_period.py:182–184`) devolve NaN quando alguma das 5 réplicas não tem célula naquela
  subfaixa. Na faixa agregada de 8–20 km todas as réplicas têm células, e o σ_jk de p2 (8,80) é
  calculado normalmente. O σ de 8–20 km não está comprometido; o que falta é o σ da subfaixa 12–20 km.

**Risco concreto numa revisão / banca**
- A manchete do `README.md` e do resumo do relatório usa uma faixa que, pelo critério L11-1 escrito
  antes, não conta no período p3. Quem cruzar `L11_faixas.csv` com `PRE:586` encontra a omissão.
- Se a defesa do denominador for usada só agora, sem estar escrita no pré-registro, ela lê como
  ajuste da regra ao resultado. Se for omitida, a crítica fica sem resposta.
- A mudança está em p3, que o próprio texto declara condicional (`PRE:696`; `README.md:130`).

**Opções**
- **A. Manter a detecção de 8–20 km e declarar.** Acrescentar ao texto que a faixa de p3 tem
  `medida = False` pelo L11-1, com a explicação do denominador e a menção a 8–12 km como subfaixa que
  passa nos dois critérios. Classe (a). Arquivos: `README.md:94` (nota), `REL:27, 285`, `MET:311`,
  `DEC:1017` (este é cópia compartilhada com `thwaites-melange-crevasses`, ver `AGENTS.md` 4b); em
  `PRE` só um adendo datado, sem reescrever o registro. Nenhum número muda.
- **B. Trocar a manchete para 8–12 km** (−23 ± 4, z −5,2; passa L11-1 e L11-2). Classe (a). Mesmos
  arquivos; o número citado muda de −32 ± 10 para −22,55 ± 4,37 (`L11_delta.csv`). O texto precisa
  dizer que 8–20 km reprova L11-1 em p3; sem isso, a troca de faixa parece seletiva.
- **C. Rebaixar para "indício".** A mudança sai da lista de "detectadas" no `README.md` e no resumo e
  fica no corpo, com as quatro variantes e a ressalva do L11-1. Classe (a). O resumo passa a ter uma
  só mudança detectada (TEIS), que por sua vez depende de M3-b.
- **D. Retirar até o p3 deixar de ser condicional** (depende de M3-h: GEMB depois de 2025,96 e S1 no
  tronco, dado novo, classe (c)). Sai do `README.md`, do resumo e de `MET:362`.
- **E. Reformular o L11-1 de modo prospectivo** (por exemplo, σ absoluto, ou σ_jk < 50 % do maior \|m\|
  dos dois períodos), registrado como nova regra com data e aplicado a todas as faixas, não só a
  esta. Classe (a) se calculado sobre `L11_faixas.csv`; nova tabela. Efeito da variante "σ_jk <
  50 % do maior \|m\| dos dois períodos" **(derivado**, `L11_faixas.csv` com `n_cel ≥ 10` e
  `sig_jk < 0,5·max(|m_a|, |m_b|)`**)**: **as 10 linhas com `detectada = True` passam a ter os dois
  períodos "medidos"**. Isso inclui p2−p1 e p3−p2 no tronco a 0–1 km (limite 38,0 e 39,7, contra σ
  de 14,8 no p2) e p2−p1 na TEIS a 3–5 km (limite 24,5, contra 16,2). **Consequência:** a opção E
  elimina a justificativa pré-registrada que M3-e (opção A) usa para não interpretar 0–1 km.

*Observação objetiva:* nas quatro variantes de L11-2, o sinal e a magnitude (−28 a −32 m/a) da queda
em 8–20 km são estáveis. O problema é de critério e de declaração, não de dado. A e B mantêm o
resultado e o declaram; C e D reduzem a afirmação. E muda a regra e só se defende se valer para todas
as faixas; nesse caso, as duas detecções em 0–1 km voltam a contar pelo L11-1.

---

### M3-b — Limiar de detecção (|z| > 2, t₄ ou FDR)

**O que está escrito hoje**
- `PRE:588–589`: "Mudança detectada se \|Δ\| > 2σ_Δ **e** o sinal se mantém com e sem a correção do L3b
  **e** com a divergência fixa". Código: `L11_melt_by_period.py:288`,
  `D["detectada"] = (D.z.abs() > 2) & D.sinal_robusto`.
- `REL:283`: "Duas mudanças passam nas três condições do critério"; `README.md:94–95` lista duas.
- `REL:164` já diz: "Com cinco grupos, cada $\sigma_{jk}$ tem só 4 graus de liberdade (erro relativo
  de cerca de 35\,\%)." Nenhum texto tira a consequência para o limiar \|z\| > 2. Nos textos
  conferidos (`README.md`, `PRE`, `MET`, `REL`) não há tratamento de comparações múltiplas; a I2c (R5)
  registra que só o caderno `notebooks/06_…` (célula 10) admite a correlação entre variantes ("~5 %").

**O que os dados mostram** — `L11_delta.csv`, filtro-padrão (72 linhas; 57 com `z` finito):

| par | setor | faixa | Δ ± σ_Δ | z | p (t₄) (derivado) | medida a / b (`L11_faixas`) |
|---|---|---|---|---|---|---|
| p2−p1 | tronco | 0–1 km | −66,40 ± 18,97 | −3,50 | 0,025 | True / **False** |
| p2−p1 | TEIS | 3–5 km | −31,42 ± 13,79 | −2,28 | 0,085 | True / **False** |
| p2−p1 | TEIS | 5–8 km | −9,20 ± 3,77 | −2,44 | 0,071 | True / True |
| p2−p1 | TEIS | 3–8 km | −17,36 ± 5,03 | −3,45 | 0,026 | True / True |
| p2−p1 | TEIS | 0–20 km | −6,08 ± 2,30 | −2,65 | 0,057 | True / True |
| p3−p2 | tronco | 0–1 km | +69,71 ± 27,14 | +2,57 | 0,062 | **False** / True |
| p3−p2 | tronco | 8–12 km | −22,55 ± 4,37 | −5,16 | 0,0067 | True / True |
| p3−p2 | tronco | 8–20 km | −32,28 ± 9,90 | −3,26 | 0,031 | True / **False** |
| p3−p1 | tronco | 8–20 km | −18,92 ± 8,89 | −2,13 | 0,100 | True / **False** |
| p3−p1 | TEIS | 8–12 km | −7,32 ± 3,05 | −2,40 | 0,074 | True / True |

Contagens **(derivado)** sobre as 57 linhas testáveis:
- \|z\| > 2: 12; com `sinal_robusto`: **10** (= `detectada`).
- Limiar t₄ bicaudal de 95 % (`scipy.stats.t.ppf(0.975, 4)` = 2,776) com `sinal_robusto`: **4**
  (tronco 0–1 km p2−p1; TEIS 3–8 km p2−p1; tronco 8–12 km p3−p2; tronco 8–20 km p3−p2). **TEIS
  0–20 km (z −2,65, p = 0,057) cai.**
- Benjamini–Hochberg sobre as 57 linhas, q < 0,05: com p sob t₄, **nenhuma** (menor q = 0,38); com p
  sob a normal, as mesmas 4 do limiar t₄.
- `detectada` e `medida` nos dois períodos: 5 (TEIS 5–8, 3–8 e 0–20 km p2−p1; tronco 8–12 km p3−p2;
  TEIS 8–12 km p3−p1). Com t₄ **e** `medida` nos dois períodos: 2 (TEIS 3–8 km p2−p1; tronco 8–12 km
  p3−p2).
- Falsos positivos esperados a \|z\| > 2 se os 57 testes fossem independentes: 57·2·P(T₄ > 2) = 6,6
  sob t₄; 2,6 sob a normal.
- Ressalva da G-I2c (c.iii): a independência não vale. As faixas se sobrepõem (3–5, 5–8 e 3–8 km;
  0–20 km contém todas) e o filtro `sinal_robusto` reduz falsos positivos. O BH supõe dependência
  positiva, e a "família" de 57 testes é uma escolha (poderia ser por setor, por par ou só as faixas
  agregadas). O ponto central se mantém: com 4 g.l., \|z\| > 2 não equivale a p < 0,05.
- Família menor, para referência **(derivado)**: mesmo com m = 8 testes, o menor p sob t₄ (0,0067,
  tronco 8–12 km p3−p2) daria q = 8 × 0,0067 = 0,053, acima de 0,05. A conclusão "nada passa em BH
  sob t₄" não depende só do tamanho da família de 57.
- A origem dos 4 g.l. é a escolha `G_JK = 5` (`L11_melt_by_period.py:32`; grupos `rgt mod 5`, linha
  240). Com mais grupos, o quantil cai: t₀,₉₇₅ com 20 g.l. = 2,09 **(derivado**,
  `scipy.stats.t.ppf(0.975, 20)`**)**. Quantas RGT há por faixa não está em nenhuma tabela, e por isso
  o G máximo viável não foi calculado aqui.

**Risco concreto numa revisão / banca**
- O próprio relatório declara 4 graus de liberdade (`REL:164`). Um examinador conclui que
  \|z\| = 2 corresponde a p ≈ 0,12, e não a 0,05.
- A mudança da TEIS em 0–20 km, que está no resumo e no `README.md:95`, não passa em t₄.
- O texto diz "duas mudanças" quando a tabela tem 10 `detectada = True`. A G-I2c confirmou isso
  como DIV-05; a TEIS 8–12 km p3−p1 não aparece em nenhum texto.

**Opções**
- **A. Manter \|z\| > 2** (regra pré-registrada) e declarar: graus de liberdade, p sob t₄ de cada
  detecção, e a lista completa das 10. Classe (a). Arquivos: `REL:27, 283–288`, `README.md:94–95`,
  `MET:303, 309–319`. Nenhum CSV muda, mas o texto muda de contagem: "duas mudanças" (`REL:27, 283`)
  passa a "dez linhas detectadas", com o agrupamento explicado.
- **B. Adotar t₄ (\|z\| > 2,776) como regra principal**, declarada como mudança posterior ao
  resultado. Ficam 4. Sai a TEIS 0–20 km do resumo e do `README.md:95`; fica a TEIS 3–8 km
  (−17 ± 5, z −3,45). Classe (a), com tabela nova derivada de `L11_delta.csv`.
- **C. Adotar FDR (BH)**: definir antes a família e a distribuição de referência. Com t₄ e família de
  57, nada passa; com a normal, passam as mesmas 4 de B. Classe (a).
- **D. Combinar com M3-a/M3-e:** exigir `medida` nos dois períodos além do limiar. Com \|z\| > 2,
  ficam 5; com t₄, ficam 2.
- **E. Aumentar o número de grupos do jackknife** (por exemplo, deixar uma RGT de fora por vez) ou
  trocar por bootstrap por RGT. Isso dá mais graus de liberdade ao σ_Δ e aproxima o limiar de 2.
  Classe (b): muda `G_JK` em `workflow/03_basal_melt/L11_melt_by_period.py` e regenera
  `L11_faixas.csv` e `L11_delta.csv`, além do L9 se for estendido a ele. O efeito nas detecções só se
  conhece rodando. As réplicas por grupo estão em cache (`L11_cel_*_g*.csv`, I2b); com outro G, os
  ajustes precisam ser refeitos.

*Observação objetiva:* a regra pré-registrada é a A, e qualquer outra é posterior ao resultado. Mas
A sem declarar os graus de liberdade expõe o texto a uma objeção estatística direta. B e C não mudam
nenhum CSV; mudam quais linhas viram manchete. E ataca a causa (G = 5), mas exige reprocessamento.

---

### M3-c — O número do tronco a 0–5 km

**O que está escrito hoje**
- `PRE:727–729` (sob "**Regra de decisão.**", `PRE:726`): "T1 + T2 fecham a diferença: a caixa é
  consistente e o número do tronco é o lagrangiano. Não fecham: a diferença fica como incerteza
  estrutural declarada, e o tronco é reportado como intervalo entre os métodos."
- `PRE:757`: "**Decisão pela regra.** T1 fecha a diferença". Logo depois, `PRE:763`: "O número do
  tronco fica 64–87 m/a em 0–5 km por dois métodos independentes."
- `REL:322`: "O número do tronco fica em 64--87\,\ma{}." `REL:345`: "é de 64--87\,\ma{} em 2019--2026,
  por dois métodos independentes". `MET:348`: "64–87 m/a por dois métodos independentes".
  `DEC:1050`: "O tronco fica em **64–87 m/a em 0–5 km**, por dois métodos." `DEC:1123` (entrada D45
  da cópia compartilhada) repete "`64–87 m/a` no tronco".
- `REL:27` (resumo) dá os números lagrangianos separados (74 ± 7 e 84 ± 8) e a caixa como
  "64--86\,\ma{}"; não contém "64–87".
- `README.md:90–92` traz os três números separados (74 ± 7; 84 ± 8 / 78 ± 4; 86 ± 10 / 64 ± 10), e
  `README.md:9` diz "An Eulerian flux box on the trunk (L13) is an independent check."

**O que os dados mostram**

| estimativa | valor (m/a) | origem |
|---|---|---|
| L9, 2019–2024 (com / sem correção) | 74,24 ± 7,03 / 69,39 ± 8,53 | `L9_0a5km.csv`, `duracao_min == 2`, `setor == "tronco"`, colunas `m_0_5`, `sig` |
| L11 p12, 2019–2024 (com / sem) | 72,96 ± 10,78 / 69,66 ± 9,81 | `L11_faixas.csv`, `periodo == "p12"`, `faixa == "0–5 km pond."` |
| L11 total, 2019,0–2026,7 (com / sem) | 84,18 ± 8,34 / 77,88 ± 3,98 | idem, `periodo == "total"` |
| caixa, porta de mar medida | 86,04 ± 9,63 **(derivado)** | `L8_caixa.csv` `[tronco, com]` `M_b_Gta` 47,62 ± `sig_M_b` 5,33 Gt/a, convertido com Ā |
| caixa, porta do BedMachine | 63,99 ± 9,58 **(derivado)** | `L13/caixa_resumo_L13.csv` `[RM5_tronco]` `M_b` 35,42 ± `s_M_b_corr` 5,30 Gt/a, convertido com Ā |

- O "87" do intervalo não é nenhum dos valores acima. A G-I2c (DIV-01) achou a origem provável:
  `L9_faixas.csv` `[duracao_min 2, sem, tronco, 0–1 km]` `m` = 87,00, uma faixa de 1 km e não a média
  de 0–5 km. O maior valor de 0–5 km é 86,04.
- Incerteza da área, não propagada hoje: `L13_T1_area.csv:area_flut_km2` vai de 571,0 a 665,0 km²
  (DP amostral 35,7 km², 5,9 % da média). Só com a área, a caixa vai de 78,1 a 90,9 m/a (porta
  medida) e de 58,1 a 67,6 m/a (BedMachine) **(derivado**, mesma conversão com a área mínima e a
  máxima**)**. Com a área em quadratura, σ = m·√((σ_M/M)² + (σ_A/Ā)²) = 10,89 (porta medida) e 10,30
  (BedMachine) **(derivado)**.
- A porta medida e a porta do BedMachine diferem em 22,05 m/a **(derivado)**, mais que a **soma** dos
  dois σ (9,63 + 9,58 = 19,20 **(derivado)**): pelo critério de soma linear do próprio projeto, os dois
  cenários da caixa não concordam entre si. Pela I2b (5.2, item 3), a tabela de onde o L08 lê a porta medida (`caixa_porta_medida_resumo.csv`,
  no irmão) não tem produtor.
- A concordância caixa × lagrangiano está em M3-g. O par BedMachine × total reprova na soma linear.

**Risco concreto numa revisão / banca**
- A regra escrita antes diz que, se T1 + T2 fecham, "o número do tronco é o lagrangiano". O texto
  declara que fecharam (`PRE:757`) e mesmo assim reporta o intervalo, que é o ramo "não fecham". Um
  examinador lê isso como escolha do ramo depois do resultado (G-I2c c.ii o trata como problema real
  de R6).
- O "87" não tem tabela de 0–5 km (DIV-01).
- "Dois métodos independentes" esbarra em M3-j: a caixa usa insumos diferentes e um campo dh/dt da
  cadeia irmã.

**Opções**
- **A. Lagrangiano, como manda a regra** (`PRE:727`). Subescolha da janela: L9 2019–2024
  (74 ± 7) ou L11 total 2019,0–2026,7 (84 ± 8); o total inclui p3, que é condicional (M3-h).
  A caixa vira verificação. Classe (a). Arquivos: `REL:322, 345`, `MET:348`, `PRE` (adendo),
  `DEC:1050` e `DEC:1123` (compartilhados): some o "64–87". `REL:27` só muda se a frase da caixa
  ("64--86") for reescrita.
- **B. Intervalo entre métodos, corrigido para 64–86** (ou 58–91 com a área) e declarado como o ramo
  "não fecham". Exige admitir que BedMachine × total não concorda (M3-g) e explicar por que se segue
  esse ramo. Classe (a). Mesmos arquivos.
- **C. Só a caixa com a porta medida (86 ± 10).** Classe (a) no texto. Fica dependente de uma tabela
  sem produtor (I2b) e do cenário de porta não validado. Ter o produtor seria tarefa no irmão,
  classe (b).
- **D. A ou B, e além disso propagar a incerteza da área** no σ da caixa (tabela nova derivada de
  `L13_T1_area.csv` e `L13/caixa_resumo_L13.csv`). Classe (a).
- **E. Números separados por método e janela, sem síntese única**, como já fazem `README.md:90–92` e,
  em parte, `REL:27`. Some qualquer "64–86" ou "64–87". Classe (a). Arquivos: `REL:322, 345`,
  `MET:348`, `DEC:1050, 1123`, adendo em `PRE`. Também exige declarar qual ramo de `PRE:726–729` se
  aplica.

*Observação objetiva:* A é a única opção que segue a regra pré-registrada ao pé da letra. B é o que o
texto faz hoje e exige justificar o desvio da regra. E evita a síntese, mas não responde qual número
a regra manda reportar. Em qualquer opção o "87" precisa de origem ou deve virar 86.

---

### M3-d — Correção L03b: com, sem ou intervalo

**O que está escrito hoje**
- `PRE:65`: "a correção vale se reduzir o erro absoluto mediano na validação em ≥ 30 % na faixa 0–5 km".
- `PRE:167–168`: "**A correção passa só em 0–5 km, e com 2 voos de validação.** É fraca. Em 5–10 km ela
  piora o erro."
- `MET:152`: "corr(d) aplicada em 0 ≤ d ≤ 5 km." `PRE:482–483`: "Toda faixa < 3 km é
  'condicional à correção'. Reporto também a versão sem correção como limite."
- `README.md:91`: "84 ± 8 / 78 ± 4" (com / sem). `README.md:90` e o resumo (`REL:27`) dão só a versão
  com correção (74 ± 7; 84 ± 8). `README.md:129`: "Bands below 3 km rely on the L03b correction, which
  is calibrated on 2009–2014 radar flights and validated on 2016–2018." (não diz "2 voos").

**O que os dados mostram**
- `L3b_validacao.csv` (colunas `n_voos_cal`, `dH_cal_mediano`, `dH_cal_dp_voos`, `n_voos_val`,
  `n_pontos_val`, `erro_sem_corr`, `erro_com_corr`, `reducao`, `passa`):

| faixa | voos cal. | dH cal. (m) | DP entre voos (m) | voos val. | pontos val. | erro sem → com (m) | redução | passa |
|---|---|---|---|---|---|---|---|---|
| 0–5 km | 10 | −90,07 | 141,74 | **2** | 93 | 162,88 → 69,47 | 0,573 | True |
| 5–10 km | 8 | −64,18 | 129,94 | 3 | 62 | 35,05 → 110,24 | −2,145 | False |

- Efeito da correção, com − sem **(derivado**, diferença das colunas indicadas**)**:

| estimativa | com | sem | com − sem |
|---|---|---|---|
| L11 total 0–5 km (`L11_faixas`, `total`, `0–5 km pond.`) | 84,18 ± 8,34 | 77,88 ± 3,98 | 6,31 |
| L11 p12 0–5 km | 72,96 ± 10,78 | 69,66 ± 9,81 | 3,31 |
| L9 0–5 km (`L9_0a5km`, `duracao_min 2`, tronco) | 74,24 ± 7,03 | 69,39 ± 8,53 | 4,85 |
| L5 língua 0–5 km (`L5_faixas_lingua_sensibilidade`, `total` × `semcorr`, `m_media`) | 70,89 | 44,99 | 25,89 |
| L8, L5 no tronco (`L8_caixa`, `m_L5`) | 64,46 ± 5,66 | 38,69 ± 4,46 | 25,77 |
| L9 TEIS 0–5 km | 23,30 ± 5,24 | 19,20 ± 5,02 | 4,11 |

- No total do L11, o σ_jk sem correção (3,98) é menos da metade do σ com correção (8,34), o que
  indica que parte do espalhamento entre grupos vem da própria correção.
- A G-I2c (c.v) confirmou nos parquets: os 2 voos de validação em 0–5 km têm medianas de −97,8 m e
  −228,0 m. A G-I2c (c.iv) também **refutou** a suspeita da I2c de reuso de dado em 5–10 km: o
  `dH_val_mediano` igual em L3 e L3b é legítimo, porque é a mediana entre 3 voos e o voo central não
  muda.

**Risco concreto numa revisão / banca**
- A versão "com" sustenta os números do resumo com uma calibração validada em 2 voos cujos vieses
  diferem por 130 m. O autor já declara essa fraqueza (`PRE:167`; `MET:136`), mas o `README.md:129`
  não dá o número de voos.
- No L11 e no L9 a escolha pesa 3–6 m/a, menos que o σ da versão com correção. Mas no total do L11
  a diferença (6,31) é 1,58 vezes o σ da versão sem correção (3,98) **(derivado**, 6,31/3,98**)**: se a
  versão sem correção virar a principal (opção B), a diferença não cabe em 1σ do número principal.
  Na L5 e no L8 a escolha pesa ~26 m/a. A sensibilidade depende da base e da amostragem perto da
  linha.

**Opções**
- **A. Com correção como principal** (estado atual), declarando "2 voos" também no `README.md:129`.
  Classe (a). Nenhum número muda.
- **B. Sem correção como principal**, com a correção como sensibilidade. Classe (a) no texto: os
  números do resumo passam a 69 ± 9 (L9) e 78 ± 4 (total), lidos dos mesmos CSVs. Arquivos:
  `README.md:90–91`, `REL:27, 260–261`, `MET:305, 358–359`, `DEC:1015`. A detecção de M3-a não muda de
  status (as quatro variantes estão em `L11_delta.csv`).
- **C. Intervalo** (por exemplo, 69–74 no L9; 78–84 no total). Classe (a). Mesmos arquivos.
- **D. Com correção e σ inflado pela diferença com − sem** (liga-se a M3-f). Classe (a) se for só
  quadratura no texto; o efeito no total está em M3-f (8,34 → 11,1 com σ_H, com a ressalva de dupla
  contagem descrita lá).
- **E. Melhorar a própria correção.** Duas vias, nenhuma avaliada aqui: validar com radar mais
  recente (USAP-DC 601860, avaliado e não baixado, `PRE:770`; dado novo, classe (c), I2c P8) ou
  trocar o degrau em 5 km (a correção cai a zero de uma vez, `MET:152`) por uma transição suave
  (mudança de método, classe (b)). O efeito em número não pode ser antecipado.

*Observação objetiva:* no número principal do tronco (L9, L11) a diferença entre A, B e C fica dentro
do σ com correção; contra o σ sem correção, no total, não (1,58σ). Na L5 e no L8 a diferença é
grande, e esses números aparecem em `PRE:259` ("45–71 m/a"), em `DEC:973` (TEIS, "L5 13–40") e em
`DEC:974` (tronco, "L5 39–65").

---

### M3-e — A faixa de 0–1 km

**O que está escrito hoje**
- `README.md:131`: "**Trunk 0–1 km band.** It drops and recovers between periods (−66 then +70 m/yr).
  It passes the detection rule but is not interpreted: it sits in the flexure zone and the 1–2 km band
  shows no change."
- `PRE:687–688`: "**Tronco 0–1 km: p2 − p1 = −66 ± 19 (z = −3,5) e p3 − p2 = +70 ± 27 (z = +2,6).**
  Passa o critério, mas **não interpreto**."; `REL:288`; `MET:314–316`.
- A mesma faixa entra na média ponderada de 0–5 km (`L11_melt_by_period.py:196–199`, pesos 1, 1, 1, 2
  por km para 0–1, 1–2, 2–3, 3–5 km) e é usada como resultado em `REL:326`: "O valor a 0--1\,km
  (81--87\,\ma{}) concorda com e sem a correção".

**O que os dados mostram**
- `L11_faixas.csv`, tronco, 0–1 km: p1 76,07 ± 26,80 (`medida` True); **p2 9,68 ± 14,77 (False,
  σ/\|m\| = 152,7 % (derivado))**; p3 79,38 ± 24,59 (True); total 90,91 ± 9,45 (True). A vizinha 1–2 km
  em p2: 63,28 ± 46,05 (False).
- `L11_delta.csv`, tronco, 0–1 km: p2−p1 −66,40 ± 18,97 (z −3,50; `lim_2sig` 37,93); p3−p2
  +69,71 ± 27,14 (z +2,57); p3−p1 +3,31 ± 22,02 (z 0,15). As duas primeiras têm `detectada = True`.
- `L9_faixas.csv` (`duracao_min 2`, tronco, 0–1 km): com 81,39 ± 6,59; sem 87,00 ± 10,70; as duas
  com `medida` True. É a origem do "81–87" de `REL:326`.
- Média de 0–5 km **sem** a faixa 0–1 km **(derivado**, (m₁₋₂ + m₂₋₃ + 2·m₃₋₅)/4 sobre
  `L11_faixas.m`; a fórmula com 0–1 km reproduz exatamente a coluna `0–5 km pond.`**)**. Não há σ,
  porque as réplicas do jackknife não estão em `results/tables/`. Segundo a I2b (5.1), elas existem
  como caches por grupo (`L11_cel_{período}_{var}_g{0..4}.csv`, gravados por
  `L11_melt_by_period.py:236–243`) na pasta de dados externa, fora do repositório:

| período | com 0–1 km (CSV) | sem 0–1 km (derivado) | diferença |
|---|---|---|---|
| p1, com | 74,25 | 73,79 | −0,46 |
| p2, com | 53,58 | 64,55 | +10,97 |
| p3, com | 68,07 | 65,25 | −2,83 |
| p12, com | 72,96 | 74,10 | +1,13 |
| total, com | 84,18 | 82,50 | −1,68 |
| total, sem | 77,88 | 72,83 | −5,04 |

**Risco concreto numa revisão / banca**
- Uso seletivo: a faixa entra na média e no "81–87" quando ajuda, e não é interpretada quando mostra
  mudança. A exclusão não está no L11-2 (I2c R4).
- Sem 0–1 km, a série de 0–5 km com correção quase perde o vale do p2: p1 → p2 → p3 passa de
  74,25 → 53,58 → 68,07 a 73,79 → 64,55 → 65,25 **(derivado**, tabela acima**)**.
- Havia uma razão pré-registrada para não contar a queda (p2 0–1 km com `medida = False`, L11-1), e o
  texto não a usa; usa "zona de flexão", que é argumento físico posterior.

**Opções**
- **A. Excluir formalmente 0–1 km das detecções pelo L11-1** (p2 com `medida = False`), substituindo
  a justificativa atual ou somando-se a ela. Classe (a). Arquivos: `README.md:131`, `REL:288`,
  `MET:314–316`, adendo em `PRE`. Coerência: a mesma regra derrubaria a manchete de 8–20 km (M3-a);
  as duas decisões se condicionam.
- **B. Excluir 0–1 km também da média de 0–5 km.** O total vai de 84,18 para 82,50 (com) e de 77,88
  para 72,83 (sem). O σ novo exige reprocessar (classe b), mas de forma leve: recalcular as médias
  por faixa sobre os caches por grupo do L11 (I2b), sem refazer os ajustes de plano. Arquivos: todos os que citam o número do tronco (`README.md:90–91`, `REL:27, 260–261`,
  `MET:305, 358–359`).
- **C. Como está**, declarando que a faixa entra na média mas não nas detecções, e por quê. Classe (a).
- **D. Tratar 0–1 km em todo lugar como "condicional à correção"** (`PRE:482`, escrito antes), sem
  excluir: a faixa continua na média de 0–5 km (os números não mudam), é reportada à parte e nunca
  como confirmação (`REL:326`). As duas detecções em 0–1 km ficam na lista como "condicionais à
  correção", e não como "não interpretadas". Classe (a).

*Observação objetiva:* B pesa pouco no total (−1,7 m/a) e muito em p2 (+11 m/a). A e D se apoiam em
critérios escritos antes (L11-1 e `PRE:482`). A obriga a aplicar a mesma regra em M3-a. D não exclui
nada, só rotula. A opção E de M3-a eliminaria a base de A.

---

### M3-f — O σ reportado

**O que está escrito hoje**
- `README.md:86`: "Values are m/yr of ice, ±1σ from a jackknife over groups of reference ground
  tracks (RGT)."
- `PRE:181`: "±150 m de incerteza estrutural de H levados até o derretimento." `PRE:262`:
  "**Incerteza estrutural de H (±150 m, L3b) pesa 4–12 m/a** por faixa, via ∇·v."
- O σ do número principal (84 ± 8, 74 ± 7) é só `sig_jk`.

**O que os dados mostram**
- `L11_faixas.csv` só grava `sig_jk`. Nenhuma tabela do L11 ou do L9 tem σ estrutural.
- `L5_faixas_total_lingua.csv`, coluna `sig_H`: 0–5 km 3,78; 5–10 km 7,34; 10–20 km 11,78; ≥ 20 km
  11,22 m/a (base L5, língua, não o tronco do L11). Coluna `sig_est` nessas mesmas quatro faixas:
  0,92–1,66. A faixa apoiada `<0` tem `sig_H` 9,19 e `sig_est` 2,37.
- Combinação para o total do tronco 0–5 km, com o σ_H da L5 como aproximação e a diferença com − sem
  como termo da correção: √(8,34² + 3,78² + 6,31²) = **11,12 m/a (derivado)**, contra 8,34 hoje.
- Erros comuns a todas as trilhas (campo de velocidade, FAC, curva L03b, posição da linha) não entram
  no jackknife por grupos de RGT, que são `rgt mod 5` e se entrelaçam no espaço (I2c R8;
  `L11_melt_by_period.py:240`).
- Efeito nas detecções: **sem dado.** Em Δ pareado, parte do σ estrutural se cancela, e nenhuma
  tabela dá o σ_H por período e faixa do L11. Calcular isso exige rodar o L11 de novo (classe b).

**Risco concreto numa revisão / banca**
- "±8" no resumo parece a incerteza total, e é só a amostral entre grupos de RGT, com 4 g.l. (o
  próprio σ tem erro relativo de ~35 %, `REL:164`).
- σ implausivelmente pequenos (por exemplo, total sem correção 0–5 km = 3,98; p3c 8–20 km = 2,65)
  passam para os z.

**Opções**
- **A. Manter só o jackknife e rotular** ("±1σ amostral, jackknife de 5 grupos de RGT; não inclui
  erro estrutural de H, velocidade e correção"). Classe (a). `README.md:86`, `REL`, `MET`.
- **B. Reportar dois σ**, amostral e ampliado (por exemplo, 84 ± 8 (amostral) ± 11 (ampliado)), com a
  fórmula derivada acima e a ressalva de que σ_H vem da L5. Classe (a), com tabela nova derivada.
  Ressalvas a declarar: (i) o σ_H (±150 m de H, `PRE:181, 262`) e a diferença com − sem tratam ambos
  do erro de H perto da linha, e somá-los em quadratura pode contar o mesmo erro duas vezes; (ii) a
  diferença com − sem é um deslocamento de um lado só (com > sem), tratado aí como 1σ simétrico;
  (iii) faltam os erros do campo de velocidade e da FAC. Os 11 m/a não são a incerteza total.
- **C. Propagar σ_H e a correção no L11** (por período e faixa, inclusive nos Δ). Classe (b): muda o
  `workflow/03_basal_melt/L11_melt_by_period.py` e acrescenta colunas a `L11_faixas.csv` e
  `L11_delta.csv`. O efeito nas detecções só se conhece rodando.

*Observação objetiva:* A é a menor mudança honesta. B dá ao leitor uma ordem de grandeza de um erro
maior que o amostral, sem reprocessar, com as ressalvas (i)–(iii). C é a única que diz quantas detecções sobrevivem a um σ completo.

---

### M3-g — Critério de concordância entre métodos (soma linear ou quadratura) e a frase de PRE:761 / MET:347

**O que está escrito hoje**
- Critério pré-registrado do L13: `PRE:722–723`, "Corrijo a caixa principal pela diferença e comparo
  de novo com o L9: **concorda se \|dif\| < σ_caixa + σ_L9**." O mesmo critério está em `PRE:485`
  (L9-3) e em `PRE:411` (L8: "Concordância se a diferença for menor que a soma dos σ").
- Frase de resultado: `PRE:761–762`, "O lagrangiano dá 74 ± 7 (L9), 73 ± 11 (p12) e 84 ± 8 (total
  2019–26): **concorda com os dois cenários** (\|dif\| < σ_caixa + σ_L)." `MET:346–347`: "Os dois
  cenários concordam com o lagrangiano (74 ± 7, 73 ± 11 e 84 ± 8)."
- `REL:322`: "\paragraph{Dois métodos independentes concordam no tronco.}"

**O que os dados mostram** — caixa **(derivado**, ver M3-c**)** contra L9 e L11 (fontes em M3-c);
|dif| e limites **(derivado)**: linear = σ₁ + σ₂, quadratura = √(σ₁² + σ₂²):

| caixa | lagrangiano | \|dif\| | limite linear | passa? | limite quadratura | passa? | \|dif\|/quadr. |
|---|---|---|---|---|---|---|---|
| porta medida 86,04 ± 9,63 | L9 74,24 ± 7,03 | 11,79 | 16,66 | sim | 11,92 | sim (no limite) | 0,99 |
| porta medida | p12 72,96 ± 10,78 | 13,07 | 20,40 | sim | 14,45 | sim | 0,90 |
| porta medida | total 84,18 ± 8,34 | 1,85 | 17,97 | sim | 12,74 | sim | 0,15 |
| BedMachine 63,99 ± 9,58 | L9 74,24 ± 7,03 | 10,25 | 16,61 | sim | 11,88 | sim | 0,86 |
| BedMachine | p12 72,96 ± 10,78 | 8,97 | 20,35 | sim | 14,42 | sim | 0,62 |
| BedMachine | total 84,18 ± 8,34 | **20,19** | 17,91 | **não** | 12,70 | **não** | 1,59 |

- **Pelo critério pré-registrado (contra o L9), os dois cenários passam**, em soma linear e em
  quadratura. A frase de `PRE:761`/`MET:347` estende a concordância ao total 2019–26, e aí o par
  BedMachine × total reprova nas duas regras (até nos arredondados: \|64 − 84\| = 20 > 18).
- Leitura do Gemini (G-I2c, b, DIV-02), que prevalece sobre a I2c: **não é critério pré-registrado
  reprovado tratado como aprovado; é uma generalização errada da frase de resultado.** A I2c tinha
  classificado como "crítica". Outro argumento a favor: a caixa cobre 2019–2025
  (`L13/caixa_balanco_anual_L13.csv`, coluna `ano`), janela mais próxima de L9/p12 que do total
  2019,0–2026,7.
- Com a incerteza da área (σ 10,89 e 10,30, M3-c) **(derivado)**, BedMachine × total continua
  reprovando: 20,19 > 10,2956 + 8,3391 = 18,63.
- **Fator da quadratura (1× ou 2×).** A coluna "\|dif\|/quadr." é um z. "\|dif\| < 1·quadratura"
  equivale a \|z\| < 1 (cerca de 68 % sob a normal) e rejeita cerca de 32 % dos pares que de fato
  concordam. A soma linear fica entre 1 e √2 vezes a quadratura. Um teste de compatibilidade a ~95 %
  usa \|dif\| < 2·quadratura (ou 1,96). **Com 2× quadratura, os seis pares passam**, inclusive
  BedMachine × total (z = 1,59 < 2; p bicaudal normal 0,11 **(derivado**,
  `2·scipy.stats.norm.sf(1.59)`**)**). O resultado de "quadratura" depende, portanto, do fator escolhido.

**Risco concreto numa revisão / banca**
- A frase "concorda com os dois cenários" é verificável e falsa para um dos seis pares. É a frase que
  sustenta "dois métodos independentes concordam" (`REL:322, 345`).
- Um revisor pode pedir quadratura no lugar da soma linear. O resultado depende do fator: com 1×
  quadratura (\|z\| < 1), porta medida × L9 fica no limite (0,99) e BedMachine × total reprova; com
  2× quadratura (\|z\| < 2), os seis pares passam. A soma linear pré-registrada fica entre os dois.

**Opções**
- **A. Manter a soma linear** (regra pré-registrada) e corrigir a frase para o que o critério diz:
  concordância com o L9 (e com p12); declarar que BedMachine × total não concorda. Classe (a).
  Arquivos: `MET:346–347`, `REL:322, 345`, adendo em `PRE`. Nenhum número muda.
- **B. Passar a quadratura** como regra principal, declarada como mudança posterior, com o fator
  escolhido explicitamente. Com 1×: as conclusões contra o L9 se mantêm, com porta medida × L9 no
  limite (11,79 contra 11,92), e BedMachine × total reprova. Com 2×: os seis pares passam, e a frase
  de `PRE:761`/`MET:347` deixa de ser falsa sob a regra nova. Classe (a), tabela nova derivada.
- **C. Reportar os critérios lado a lado**, com a tabela acima (seis pares × soma linear, 1× e 2×
  quadratura) e os z. Classe (a).
- Em qualquer opção: "dois métodos independentes" também depende de M3-j (insumos diferentes) e de
  M3-c (que número se reporta).

*Observação objetiva:* o critério pré-registrado passa. O erro está na frase de resultado, e a
correção mínima é textual (A). B com 2× tornaria verdadeira, por uma regra adotada depois, uma
frase que é falsa pela regra escrita antes; B com 1× é mais exigente que a regra original. C mostra
a dependência do fator sem escolher.

---

### M3-h — O período p3 (2024,0–2026,7)

**O que está escrito hoje**
- `PRE:593–594` (L11-4): "Após 2025,96 a FAC é mantida; reporto o efeito: refaço p3 só até 2025,96
  com duração ≥ 1,5 a. Se m de 0–5 km mudar mais que σ_jk, p3 fica 'condicional à FAC'."
- `PRE:696–698`: "**L11-4 (p3 sem forçante): p3 fica condicional.** … o tronco 0–5 km cai de 68 ± 14
  para 28 ± 10, mais que σ_jk. Este teste não separa o efeito da FAC mantida do efeito de uma janela
  mais curta".
- `PRE:653–654`: com a regra IceLines, "Em T_ref = 2024,0 a janela de ±0,5 a só tem os ciclos 20–22
  (2023,6–2024,0), metade da janela: **p3 declarado**."
- `README.md:130` e `REL:298` declaram o p3 condicional. O resumo (`REL:27`) e `README.md:91, 94` usam
  números que dependem do p3 (total 2019,0–2026,7 e a mudança de 8–20 km).
- Definições no código: `L11_melt_by_period.py:36–37`, p3 = 2024,0–2026,73 (divergência 2024–2025),
  p3c = 2024,0–2025,96 (`span` 1,5).

**O que os dados mostram** — `L11_faixas.csv`, filtro-padrão, tronco:

| faixa | p3 | p3c | p3 − p3c (derivado) | p3 só GEMB (`facg`, sem σ) |
|---|---|---|---|---|
| 0–5 km pond. | 68,07 ± 14,08 (288 cél.) | 28,31 ± 9,86 (171 cél.) | 39,77 | 68,40 |
| 8–20 km | 15,54 ± 9,38 (129; False) | 9,62 ± 2,65 (33; True) | 5,92 | 14,52 |
| 8–12 km | 17,30 ± 8,03 (73; True) | 15,16 ± 12,70 (28; False) | 2,14 | 16,75 |
| 12–20 km | 13,25 ± 16,77 (56; False) | −21,43 ± 19,98 (5; False) | 34,68 | — |
| TEIS 0–20 km | 8,60 ± 1,29 (364; True) | 6,94 ± 2,08 (366; True) | 1,66 | — |

(A linha TEIS usa `setor == "TEIS"`. No tronco a 12–20 km o p3c fica com 5 células. Na TEIS, a
amostra quase não muda com o corte.)

- A queda a 8–20 km aparece também no p3c (9,62, `medida` True, mas com 33 células).
- A sensibilidade "só GEMB" (`correcao == "facg"`) muda pouco o p3 (68,40 contra 68,07; 14,52 contra
  15,54). Isso sugere que o **modelo** de firn pesa pouco, mas não testa o **congelamento** depois de
  2025,96, que é a dúvida do L11-4 (I2c R9).
- `L11_origem.csv`: `concordancia` 0,706, `n_celulas` 1696, `passa` False (L11-0 reprovado; a origem
  de 2024,0 tem metade da janela de ciclos).
- Velocidade de 2025 só do ITS_LIVE; o S1 verificou só um canto da TEIS (`README.md:132`). As tabelas
  do L12 (S1) estão fora deste repositório (I2c R7). Não há dado aqui para medir o erro de advecção
  no p3.

**Risco concreto numa revisão / banca**
- O texto declara o p3 condicional, mas a manchete de mudança (M3-a) e o número de 2019,0–2026,7 do
  resumo dependem dele.
- Quatro fontes de dúvida se somam no p3: FAC congelada, velocidade só do ITS_LIVE, origem com meia
  janela e SMB truncado. `L11_melt_by_period.py:58,73` usa o SMB só até `min(t1, 2026,0)` ("2026 →
  2025"), e o p3 vai até 2026,73. O teste L11-4 não separa essas fontes.

**Opções**
- **A. Manter o p3 condicional como está** e levar a condição a toda frase que use o p3: resumo,
  `README.md:91, 94`, `REL:27`. Classe (a).
- **B. Tirar o p3 do resumo**: número principal 2019–2024 (L9 74 ± 7 ou p12 73 ± 11) e mudança de
  8–20 km fora da manchete (liga-se a M3-a, opções C/D). Classe (a).
- **C. Adiar o p3 até haver GEMB depois de 2025,96 e S1 no tronco** (dado novo, classe (c); I2c P8).
  O p3 sai de todos os textos até lá.
- **D. Reportar p3 e p3c lado a lado** em todas as faixas, com o efeito de janela declarado. Classe (a),
  tabela nova derivada de `L11_faixas.csv`.

*Observação objetiva:* em 0–5 km, p3 e p3c diferem 40 m/a, mais que a soma dos σ. Em 8–20 km a queda
aparece nas duas versões. A decisão sobre o p3 e a decisão M3-a não são independentes.

---

### M3-i — A afirmação de pré-registro sem prova de data

**O que está escrito hoje**
- `README.md:11`: "Every test was written in `docs/preregistration.md` before it was run. Failed tests
  are reported as failed."
- `REL:52`: "Todo teste foi escrito em \texttt{docs/preregistration.md} antes de ser executado … Os
  resultados foram registrados depois, sem mudar o critério." `REL:27` (resumo): "Todos os testes
  foram escritos antes de rodar (pré-registro)".
- `PRE:1`: "# Plano da língua — critérios escritos ANTES (2026-12-07)"; `PRE:3`: "Extracted on
  2026-12-10 from the joint pre-registration log".

**O que os dados mostram** (não há CSV; são fatos de versionamento, reconferidos nesta tarefa)
- Neste repositório, `docs/preregistration.md` entra no primeiro commit, `cbeeee4`
  (2026-12-10 20:06:28 −0300), junto com critérios e resultados
  (`git log --diff-filter=A -- docs/preregistration.md`).
- A fonte, `THWAITES-PROJECT/LINGUA/docs/PLANO.md`, não está em nenhum git:
  `git -C ".../LINGUA" rev-parse --show-toplevel` → `D:/WILLIAM/ARTIGO PIBIC ANTARTICA`;
  `git ls-files THWAITES-PROJECT/LINGUA | wc -l` → 0; `git check-ignore -v …/PLANO.md` →
  `.gitignore:30:*.md`.
- `PLANO.md` foi modificado pela última vez em 2026-12-10 17:40:22, depois de todos os logs: `L3.log`
  2026-12-07 21:33:08; `L3b.log` 21:35:40, 2 min 32 s depois.
- Mudanças de critério depois do resultado. A contagem da I2c ("quatro") foi corrigida pela G-I2c
  (c.ii), que prevalece:
  1. L8 TEIS: troca *post hoc* não declarada (ver bloco 2, DIV-03);
  2. L3, exclusão de faixas sem correção: reinterpretação **declarada** e decidida pelo usuário
     (`PRE:172–181`);
  3. L5, critério 3 (`PRE:217–218`): fórmula degenerada anulada (`PRE:260–261`). Observação da
     G-I2c: com σ = \|d\|/√2, "\|d\| < σ" é **sempre falso**, e não "sempre verdadeiro" como diz
     `PRE:260`;
  4. L13: não é mudança de critério; o L9-3 (`PRE:486–487`) previa a etapa.
  O problema real do L13 é outro: o texto não seguiu o ramo de `PRE:727` (ver M3-c).

**Risco concreto numa revisão / banca**
- Uma banca pode perguntar como se prova que o critério veio antes. Hoje a resposta é "pela palavra
  do autor".
- "Sem mudar o critério" (`REL:52`) é contradito por um caso no mínimo (L8 TEIS) e por dois casos
  declarados de reinterpretação ou anulação.

**Opções**
- **A. Manter a frase.** São dois problemas diferentes: a data ("escrito antes") fica sem prova
  verificável, e "sem mudar o critério" (`REL:52`) é **contradito pelos fatos**, por uma mudança não
  declarada (L8 TEIS) e por duas declaradas (L3, L5-3). Manter a segunda parte deixa uma afirmação
  falsa no texto.
- **B. Qualificar**: "critérios registrados num plano de trabalho datado, sem versionamento
  independente; uma mudança posterior não declarada (L8 TEIS) e duas declaradas (L3, L5-3)".
  Classe (a). Arquivos: `README.md:11`, `REL:27, 52`. Corrigir também "sempre verdadeiro" em
  `PRE:260` por adendo.
- **C. Versionar daqui em diante**: todo critério novo entra num commit antes da rodada, e o hash
  é citado no resultado. Combinável com B. Classe (a); mudança de processo, registrada em
  `docs/decisions.md`.
- **D. Tirar o rótulo formal de "pré-registro"** e falar em "critérios definidos a priori no plano de
  trabalho, sem carimbo independente". A questão da data (sem prova) fica separada da imutabilidade,
  que exige correção factual em qualquer opção (as três mudanças acima). Classe (a). Arquivos:
  `README.md:11`, `REL:27, 50–52`. O nome do arquivo `docs/preregistration.md` é assunto da
  arquitetura-alvo (`AGENTS.md` 4b), não desta decisão.

*Observação objetiva:* B e D corrigem a afirmação sem tirar o valor do registro, que existe e é
detalhado; D também troca o rótulo. A mantém uma frase ("sem mudar o critério") que os próprios
registros contradizem.

---

### M3-j — Insumos diferentes da cadeia irmã (ITS_LIVE 120 m × 480 m; IMAU-FDM × GEMB)

**O que está escrito hoje**
- `README.md:9`: "An Eulerian flux box on the trunk (L13) is an independent check."
- `README.md:111–112`: "| IMAU-FDM, GEMB | firn air content | companion project (`data/auxiliares`) |";
  "| RACMO, GEMB | surface mass balance | companion project |".
- `MET:150–151`: "FAC: IMAU-FDM até 2023,98; depois, IMAU(2023,98) mais a anomalia do GEMB; mantida
  constante após 2025,96, fim do GEMB. Sensibilidade com FAC só do GEMB."
- `MET:251–252`: "Os dois métodos compartilham só o ICESat-2." Nenhum texto diz que a caixa e o
  lagrangiano usam campos de velocidade e de firn diferentes.

**O que os dados mostram**
- Fatos de interface (I2b 2.1 e 5.3, não há CSV): o lagrangiano (L03–L11) usa
  `velocity_itslive_annual.nc` (ITS_LIVE 120 m, 2019–2025) e FAC IMAU-FDM (emendada com GEMB no
  L10/L11); a caixa (L13, via código do irmão) usa `itslive_anual_480m.nc` (480 m, 2018–2025), FAC e
  SMB do GEMB e o `dhdt_1000m.nc` da cadeia irmã. No L11, o SMB do lagrangiano é RACMO 2019–22 +
  GEMB com viés depois (`L11_melt_by_period.py:58,70`), truncado em 2026,0 (linha 73). "2018–2022" é
  só o intervalo do arquivo (`racmo_smb_ase_2018_2022.nc`, I2b 2.1).
- A única sensibilidade a insumo gravada aqui é a do firn no lagrangiano: `L11_faixas.csv`,
  `correcao == "facg"` (FAC só do GEMB, sem σ). Total 0–5 km: 84,03 contra 84,18 (com); p12 73,54
  contra 72,96; p3 8–20 km 14,52 contra 15,54.
- **Falta dado** para a velocidade: nenhuma tabela deste repositório compara o lagrangiano com 120 m
  e com 480 m, nem a caixa com 120 m. O efeito da diferença de velocidade não pode ser estimado sem
  rodar (classe b).
- "Compartilham só o ICESat-2" (`MET:251–252`) é contradito pela I2b (5.2, item 2): a caixa usa o
  `dhdt_1000m.nc` e o `k_s1` da cadeia irmã. O "controle independente" depende de uma decisão aberta
  no irmão (A6, calibração S1).
- Ordem de grandeza da A6, só na velocidade: no irmão,
  `thwaites-dynamic-thinning/outputs/tables/rebuttal_A6_sentinel1.csv`, coluna `K`, dá 0,939 (verão,
  usado), 0,972 (extrapolado a offset nulo) e 1,000 (sem calibração), ou seja, +3,5 % e +6,5 % na
  velocidade **(derivado**, K/0,939 − 1**)**. O efeito no M_b da caixa não é proporcional (o M_b é o
  resíduo de fluxos grandes, `PRE:708–709`) e não está em nenhuma tabela. Medi-lo exige rodar o L13,
  que hoje não roda (`AGENTS.md` 4a).
- A escolha de arquitetura da I2b, P1 × P2 × P3 (de onde vêm o código do método e os insumos do L13,
  I2b seção 8), foi encaminhada ao autor e fica fora deste memorando. Ela condiciona as opções B e C.

**Risco concreto numa revisão / banca**
- A concordância de M3-g mistura erro de método com diferença de insumo. Um examinador que leia o
  código do L13 vê outro campo de velocidade e outro firn e pergunta o que se está comparando.
- "Independent check" e "compartilham só o ICESat-2" são afirmações verificáveis e, pelo inventário
  I2b, imprecisas.

**Opções**
- **A. Declarar**: listar no `README.md` (Known limitations) e em `MET` os insumos de cada método e
  corrigir "compartilham só o ICESat-2". Classe (a). Nenhum número muda. Citar a sensibilidade
  `facg` (firn) como única medida.
- **B. Testar a sensibilidade**: rodar o lagrangiano com ITS_LIVE 480 m (ou a caixa com 120 m) e, se
  possível, com o mesmo SMB. Classe (b): muda `workflow/` (parâmetro de entrada) e cria tabelas novas.
  Depende de o L13 voltar a rodar (código externo movido no irmão, `AGENTS.md` 4a).
- **C. Unificar** os insumos dos dois métodos. Classe (b), alto custo: muda L03–L11 ou o código do irmão
  e regenera as tabelas do derretimento (todas as de L5 a L13). Exige pergunta antes sobre qual
  produto prevalece (regra 2 do `AGENTS.md`: não assumir produto).

*Observação objetiva:* A é a correção mínima que torna o texto verdadeiro. Insumos diferentes
**aumentam** a independência dos erros entre os dois métodos, mas tiram a comparação controlada:
erro de método e erro de insumo se misturam na diferença. O que limita a independência é o que os
dois métodos **compartilham**: o ICESat-2, e a caixa depende do `dhdt_1000m.nc` e do `k_s1` do irmão.
B separa erro de método de erro de insumo; C troca independência por comparabilidade.

---

## Bloco 2 — Divergências confirmadas ou achadas pelo Gemini

### DIV-03 — L8, TEIS: "concorda" com a regra trocada

**O que está escrito hoje**
- Critério: `PRE:411`, "Concordância se a diferença for menor que a soma dos σ."
- Resultado: `PRE:443`, "**TEIS: concorda.** A caixa cai entre as duas versões da L5." `REL:240`: "Na
  TEIS, a caixa (25\,$\pm$\,3\,\ma{}) cai entre as duas versões lagrangianas: concordam." `MET:253`:
  "a TEIS concordou (25 ± 3)". `DEC:973`: "**TEIS concorda** (caixa 25 ± 3 m/a; L5 13–40)".

**O que os dados mostram** — `L8_caixa.csv` (colunas `m_caixa`, `sig_m_caixa`, `m_L5`, `sig_m_L5`,
`dif`, `concorda`):

| setor | correção | caixa | L5 | dif | soma dos σ (derivado) | quadratura (derivado) | `concorda` |
|---|---|---|---|---|---|---|---|
| TEIS | com | 24,73 ± 3,31 | 39,60 ± 5,80 | −14,87 | 9,10 | 6,67 | **False** |
| TEIS | sem | 24,73 ± 3,31 | 13,36 ± 0,94 | 11,37 | 4,24 | 3,44 | **False** |
| tronco | com | 136,74 ± 15,30 | 64,46 ± 5,66 | 72,28 | 20,96 | 16,31 | False |
| tronco | sem | 136,74 ± 15,30 | 38,69 ± 4,46 | 98,05 | 19,76 | 15,94 | False |

- O código aplica a regra pré-registrada (`workflow/03_basal_melt/L08_melt_alternative_methods.py:165`,
  `Bx["concorda"] = Bx.dif.abs() < (Bx.sig_m_caixa + Bx.sig_m_L5)`); as quatro linhas dão `concorda = False`. "Cair entre as duas versões" é outra regra, que não está
  no pré-registro.
- Leitura favorável ao autor (G-I2c, b): a correção L03b não foi calibrada na TEIS, então a L5 da TEIS
  tem incerteza estrutural de 13 a 40 m/a, e a caixa no meio disso tem sentido físico. No L9, depois,
  a TEIS 0–5 km (`L9_0a5km.csv`, `duracao_min 2`, `setor == "TEIS"`) dá 23,30 ± 5,24 (com) e
  19,20 ± 5,02 (sem). Contra a caixa, \|dif\| = 1,43 e 5,54, abaixo da soma dos σ (8,55 e 8,33) e da
  quadratura (6,20 e 6,01) **(derivado)**.
- A G-I2c confirmou integralmente esta divergência como a única que é, de fato, "critério
  pré-registrado reprovado relatado como aprovado".

**Risco concreto numa revisão / banca**
- É o caso mais claro de troca de regra depois do resultado, e contradiz diretamente `REL:52` ("sem
  mudar o critério"; ver M3-i).
- A frase está em quatro documentos; `DEC` é compartilhado com outros dois repositórios.

**Opções**
- **A. Relatar como reprovado** pelo critério do L8 e apresentar "cai entre as versões" como leitura
  física posterior, declarada como tal. Classe (a). Arquivos: `REL:240`, `MET:253`, adendo em `PRE`
  (sem reescrever `PRE:443`), `DEC:973` (coordenar com os repositórios que o compartilham).
- **B. A, e além disso citar a concordância posterior com o L9** (TEIS 23 ± 5 e 19 ± 5 contra
  25 ± 3), que passa pela regra original. Classe (a); os números do L9 vêm de `L9_0a5km.csv`, e as
  diferenças são derivadas.
- **C. Manter "concorda".** Contraria a regra 3.1 do `AGENTS.md`: o texto diverge da tabela
  (`concorda = False`).

*Observação objetiva:* A e B corrigem a divergência sem perder o argumento físico. B acrescenta um
teste que passa pela regra original, mas feito em outra etapa (L9) e em outra base. C deixa uma
divergência texto × tabela conhecida.

---

### DIV-21 (nova, achada pela G-I2c) — fração coerente da língua: "20–32 % em todos os ciclos"

**O que está escrito hoje**
- `PRE:112–114`: "A fração das células observadas da língua que é coerente fica em 20–32 % em todos
  os ciclos de 2019 a 2023, sem tendência."
- `PRE:277–278`: "A fração … fica em 20–32 % por ciclo, sem tendência em 2019–2023 (painel c). O
  mélange e a água ocupam 57–82 %."
- `REL:116`: "fica em 20--32\,\% em todos os ciclos de 2019 a 2023, sem tendência". `REL:194`: "em
  cada ciclo, só 20--32\,\% das células observadas da língua são gelo coerente".

**O que os dados mostram** — `results/figure_data/lingua_fracao_coerente.csv` (colunas `cycle`, `t`,
`obs`, `coe`, `mel`; 21 ciclos, 2 a 22). O CSV não tem script produtor (`README.md:133`):
- Todos os ciclos: `coe` de **10,70 %** (ciclo 22, `obs` 215) a 31,88 %; `mel` de 57,00 % a 81,62 %.
- O gráfico (`figures/basal_melt/tongue_melt.R:12`) filtra `obs >= 500` e tira o ciclo 22. Mesmo
  assim, `coe` vai de **12,44 %** (ciclo 9, `obs` 1077) a 31,88 %.
- Só tirando também o ciclo 9 o mínimo chega a 19,53 % (ciclo 7), que arredonda para 20 %. Nesse
  recorte, porém, `mel` vai só a 75,16 %. O "57–82 %" do texto inclui o ciclo 9 (81,62 %), e o
  "20–32 %" não. Os dois intervalos do mesmo parágrafo usam recortes diferentes **(derivado**, mínimos e
  máximos por recorte**)**.

**Risco concreto numa revisão / banca**
- "Em todos os ciclos" é verificável e falso no CSV que o próprio painel usa. Pesa pouco no resultado
  de derretimento (descreve a máscara, não o m), mas é divergência texto × dado (regra 3.1).
- A origem do CSV não é reproduzível hoje (exportado à mão).

**Opções**
- **A. Corrigir o intervalo** para o recorte do gráfico (12–32 %, com `obs ≥ 500`) ou para todos os
  ciclos (11–32 %), dizendo qual recorte foi usado. Classe (a). Arquivos: `PRE` (adendo), `REL:116, 194`.
- **B. Manter 20–32 % e declarar a exclusão** dos ciclos 9 e 22 (e o critério), com o `mel`
  recalculado no mesmo recorte (57–75 %). Classe (a). Exclusão posterior ao resultado, que deve ser
  declarada como tal.
- **C. A ou B, e além disso gerar o CSV por script** (regra 3.2; I2c P6). Classe (b).

*Observação objetiva:* A é a correção mínima. B exige justificar por que os ciclos 9 e 22 saem.

---

## Afirmações da I2c que não se reproduzem, ou se reproduzem só em parte

- **"Critérios pré-registrados que reprovam na tabela, mas que o texto relata como aprovados"
  (DIV-02, 03, 04, 18)** (`I2c.md:28–29`, R10). Só DIV-03 se reproduz assim. DIV-02: o critério
  pré-registrado é contra o L9 e passa; o erro é a frase de resultado (M3-g). DIV-04: L11-2 passa e
  L11-1 reprova só em p3 8–20 km, por efeito do denominador; 8–12 km passa nos dois (M3-a). DIV-18:
  `L8_curva.csv` `[p1, com]` dá `curva_valida = False` (`L` = 5,35 ± 2,95), como diz a I2c, mas o texto
  relata um resultado nulo, e a G-I2c o rebaixou a omissão menor.
- **"Quatro mudanças de critério depois do resultado"** (I2c R1). Pela G-I2c, que prevalece: 1 não
  declarada (L8 TEIS), 1 declarada (L3), 1 anulação de fórmula degenerada (L5-3) e 1 que não é
  mudança (L13) (M3-i).
- **Suspeita de reuso de dado em L3b 5–10 km** (I2c R2, P5). O número igual se confirma
  (`L3_validacao.csv:dH_mediano` = `L3b_validacao.csv:dH_val_mediano` = −20,1035), mas a G-I2c
  refutou a suspeita lendo o código e os parquets; não reprocessei.
- **"Esperado de 6,6 falsos positivos"** (I2c R5). O número se reproduz (57·2·P(T₄ > 2) = 6,62), mas
  supõe testes independentes, o que não vale (M3-b).
- **"M3-c (1): lagrangiano 74–84"** (I2c seção 7). A regra `PRE:727` dá "o lagrangiano" sem fixar a
  janela; 74–84 é a faixa entre L9 e o total, e a escolha entre os dois é subdecisão do autor (M3-c,
  opção A).
- **"M3-d: 71 contra 45 (L5)"** (I2c seção 7). Reproduz-se (`m_media` 70,89 e 44,99), mas é a língua
  da L5, não o tronco. No tronco do L8 (`L8_caixa.m_L5`) a diferença é 64,46 contra 38,69.
- **Falso órfão "r = 0,37 em 147 células"** (I2c seção 3: "não gravado"). Tem origem:
  `results/figure_data/lingua_celulas.csv` (554 células; 147 com `m_par` e `m_impar` não vazios) dá
  r de Pearson entre `m_par` e `m_impar` = 0,374 **(derivado**, `corr()` do pandas sobre as 147**)**. O
  número confere com `PRE:247`, `MET:202` e `REL:190, 204, 336`. O CSV está em `results/figure_data/`,
  sem script produtor (`README.md:133`), e por isso ainda não cumpre a regra 3.2 de origem em
  `results/tables/`.
- **Divergência perdida pela I2c:** fração coerente da língua (DIV-21, bloco 2).
- Os demais números da seção 7 da I2c e de `I2c_riscos_numeros.txt` usados aqui se reproduzem com
  precisão de máquina a partir de `results/tables/`.

---

## Tabela-resumo de decisão

Marque uma opção por linha (ou combine, quando o memorando disser que dá). As opções (b) exigem
reprocessamento e registro em `docs/decisions.md`; a (c) exige dado novo; as demais são texto ou
tabela derivada (classe a).

| # | Decisão | A | B | C | D | E | Arquivos atingidos (principais) |
|---|---|---|---|---|---|---|---|
| M3-a | Tronco 8–20 km, p3 − p2 | [ ] manter e declarar `medida = False` | [ ] manchete passa a 8–12 km | [ ] rebaixar a "indício" | [ ] retirar até o p3 deixar de ser condicional (c) | [ ] reformular L11-1 prospectivamente | `README.md:94`, `REL:27, 285`, `MET:311, 362`, `DEC:1017`, adendo em `PRE` |
| M3-b | Limiar de detecção | [ ] \|z\| > 2 e declarar g.l. | [ ] t₄ (4 de 10) | [ ] FDR (definir família) | [ ] limiar + `medida` nos dois períodos | [ ] mais grupos no jackknife (b) | `README.md:94–95`, `REL:27, 283–288`, `MET:303–319` |
| M3-c | Número do tronco 0–5 km | [ ] lagrangiano (regra `PRE:727`); janela: [ ] L9 [ ] total | [ ] intervalo 64–86, ramo "não fecham" | [ ] só caixa com porta medida | [ ] A ou B + σ da área | [ ] números separados, sem síntese | `REL:322, 345`, `MET:348`, `DEC:1050, 1123`, `README.md:90–92` |
| M3-d | Correção L03b | [ ] com (atual) + "2 voos" no README | [ ] sem como principal | [ ] intervalo | [ ] com + σ inflado (ver M3-f) | [ ] melhorar a correção (b/c) | `README.md:90–91, 129`, `REL:27, 260–261`, `MET:305, 358–359` |
| M3-e | Faixa 0–1 km | [ ] excluir das detecções pelo L11-1 | [ ] excluir também da média (b, para o σ) | [ ] como está, declarado | [ ] condicional em todo lugar | — | `README.md:131`, `REL:288, 326`, `MET:314–316` |
| M3-f | σ reportado | [ ] só jackknife, rotulado | [ ] dois σ (amostral e ampliado) | [ ] propagar no L11 (b) | — | — | `README.md:86`, `REL`, `MET`, `L11_*.csv` se C |
| M3-g | Concordância entre métodos | [ ] soma linear; corrigir a frase | [ ] quadratura (fator: [ ] 1× [ ] 2×) | [ ] regras lado a lado | — | — | `MET:346–347`, `REL:322, 345`, adendo em `PRE` |
| M3-h | Período p3 | [ ] condicional, levado a toda frase | [ ] fora do resumo | [ ] adiar até GEMB > 2025,96 e S1 no tronco (c) | [ ] p3 e p3c lado a lado | — | `README.md:91, 94, 130`, `REL:27, 298` |
| M3-i | Afirmação de pré-registro | [ ] manter | [ ] qualificar | [ ] versionar daqui em diante (combinável com B) | [ ] tirar o rótulo "pré-registro" | — | `README.md:11`, `REL:27, 50–52`, `PRE:260` (adendo) |
| M3-j | Insumos diferentes da cadeia irmã | [ ] declarar | [ ] testar a sensibilidade (b) | [ ] unificar (b) | — | — | `README.md:9, 111–112`, `MET:150–151, 251–252` |
| DIV-03 | L8 TEIS "concorda" | [ ] relatar reprovado + leitura física | [ ] A + concordância posterior no L9 | [ ] manter "concorda" | — | — | `REL:240`, `MET:253`, `DEC:973`, adendo em `PRE` |
| DIV-21 | Fração coerente "20–32 %" | [ ] corrigir o intervalo e dizer o recorte | [ ] manter e declarar a exclusão dos ciclos 9 e 22 | [ ] A ou B + CSV por script (b) | — | — | `REL:116, 194`, adendo em `PRE` |

Dependências entre as decisões, a pesar juntas:
- M3-a, M3-e e M3-b: usar o L11-1 para excluir 0–1 km (M3-e, A) exige aplicá-lo também a 8–20 km
  (M3-a); o limiar (M3-b) decide quantas detecções restam.
- M3-a e M3-h: a manchete de 8–20 km está no p3.
- M3-c, M3-g e M3-j: o número do tronco e a palavra "independentes" dependem da regra de
  concordância e dos insumos.
- M3-d e M3-f: o σ da correção pode entrar no σ total.

Edições em `docs/preregistration.md` aparecem acima sempre como **adendo datado**. Reescrever o
registro de resultados apagaria a trilha que M3-i discute. `docs/decisions.md` é cópia compartilhada
com `thwaites-melange-crevasses` (`AGENTS.md` 4b), e mudar o texto dele exige coordenar os
repositórios.
