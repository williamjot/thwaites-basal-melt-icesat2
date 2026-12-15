# Cadernos didáticos — derretimento basal da Thwaites com ICESat-2

Oito cadernos Jupyter, em português, que explicam como este repositório estima o derretimento na base do gelo flutuante perto da linha de aterramento, para quem não é da área: física (flutuação, conservação de massa), matemática (derivada material, diferenças finitas, integração de trajetórias), estatística (mínimos quadrados, Monte Carlo, jackknife, detecção de mudança) e as limitações. Cada caderno ensina com **dados sintéticos** e termina com as **tabelas reais** de `results/tables/`.

| Caderno | Assunto |
|---|---|
| [00](00_plataformas_de_gelo_flutuacao.ipynb) | Plataformas de gelo, flutuação (K = 9,261) e os resultados principais |
| [01](01_espessura_hidrostatica.ipynb) | Espessura hidrostática, propagação de erros e validação contra radar (L03/L03b) |
| [02](02_mascara_gelo_coerente.ipynb) | Máscara de gelo coerente (L02): F = 15 m, L = 3 km e sensibilidade |
| [03](03_conservacao_de_massa.ipynb) | Conservação de massa: forma Euleriana e Lagrangiana do derretimento |
| [04](04_advecao_e_ajuste_de_meng.ipynb) | Advecção de parcelas (RK2) e o ajuste de Meng com seus critérios |
| [05](05_divergencia_do_fluxo.ipynb) | Divergência do fluxo: derivadas numéricas e amplificação de ruído |
| [06](06_jackknife_e_deteccao_de_mudanca.ipynb) | Jackknife por grupos de trilhas e detecção de mudança entre períodos (L11) |
| [07](07_caixa_de_fluxo_e_limitacoes.ipynb) | Caixa de fluxo Euleriana (L08/L13), curva m(d) e limitações |

**Como rodar**: abra a partir desta pasta (`notebooks/`), porque os cadernos leem `../outputs/tables`. Dependências: `numpy`, `pandas`, `matplotlib`, `scipy`. Os cadernos já vêm executados.

**O que os cadernos não são**: não reproduzem a cadeia de `scripts/` (que depende de dados em `lingua_data` e do projeto irmão), e os exemplos sintéticos simplificam a realidade de propósito.

A pasta [`estudo/`](estudo/README.md) tem um caderno de física e matemática e um de estatística, com exercícios de código e conferência automática. Comece por ela se o objetivo é aprender os métodos.
