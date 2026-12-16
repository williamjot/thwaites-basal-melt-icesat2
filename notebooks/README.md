# Cadernos didáticos — derretimento basal da Thwaites com ICESat-2

Doze cadernos Jupyter, em português, que explicam como este repositório estima o derretimento na base do gelo flutuante perto da linha de aterramento, para quem não é da área: física (flutuação, conservação de massa), matemática (derivada material, diferenças finitas, integração de trajetórias), estatística (mínimos quadrados, Monte Carlo, jackknife, detecção de mudança) e as limitações. Cada caderno ensina com **dados sintéticos** e termina com as **tabelas reais** de `outputs/tables/`.

| Caderno | Assunto |
|---|---|
| [00](00_plataformas_de_gelo_flutuacao.ipynb) | Plataformas de gelo, flutuação (K = 9,261) e os resultados principais |
| [01](01_espessura_hidrostatica.ipynb) | Espessura hidrostática, propagação de erros e validação contra radar (`avaliar_erro_hidrostatico`, `avaliar_erro_hidrostatico_coerente`) |
| [02](02_mascara_gelo_coerente.ipynb) | Máscara de gelo coerente (`mascarar_gelo_coerente`): F = 15 m, L = 3 km e sensibilidade |
| [03](03_conservacao_de_massa.ipynb) | Conservação de massa: forma Euleriana e Lagrangiana do derretimento |
| [04](04_advecao_e_ajuste_de_superficie.ipynb) | Advecção de parcelas (RK2) e o ajuste de superfície com seus critérios |
| [05](05_divergencia_do_fluxo.ipynb) | Divergência do fluxo: derivadas numéricas e amplificação de ruído |
| [06](06_jackknife_e_deteccao_de_mudanca.ipynb) | Jackknife por grupos de trilhas e detecção de mudança entre períodos |
| [07](07_caixa_de_fluxo_e_limitacoes.ipynb) | Caixa de fluxo Euleriana (`comparar_metodos_derretimento`, `dividir_caixa_fluxo`) e limitações |
| [08](08_base_atl06_e_espessura.ipynb) | Base ATL06, espessura h_eq e linha de aterramento composta (`montar_base_atl06`, `montar_base_espessura`) |
| [09](09_parcelas_que_cruzam_a_linha.ipynb) | Parcelas que cruzam a linha de aterramento (`cruzar_linha_aterramento`) |
| [10](10_curva_m_de_d.ipynb) | A curva m(d): ajuste robusto, bootstrap e jackknife (`comparar_metodos_derretimento`) |
| [11](11_derretimento_por_periodo.ipynb) | Derretimento por período 2019–2026 e o que dá para detectar (`estimar_derretimento_por_periodo`) |

**Como rodar**: abra a partir desta pasta (`notebooks/`), porque os cadernos leem `../outputs/tables`. Dependências: `numpy`, `pandas`, `matplotlib`, `scipy`. Os cadernos já vêm executados; `tests/test_cadernos.py` confere que cada um ainda roda do começo ao fim contra `outputs/tables`.

**O que os cadernos não são**: não reproduzem o `scripts/` (que depende de dados em `lingua_data` e do repositório irmão), e os exemplos sintéticos simplificam a realidade de propósito.

A pasta [`estudo/`](estudo/README.md) tem um caderno de física e matemática e um de estatística, com exercícios de código e conferência automática. Comece por ela se o objetivo é aprender os métodos.
