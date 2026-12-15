# Cadeia de análise do derretimento basal, da base ATL06 já extraída no irmão até as figuras.
#
#   pip install -e .                 # uma vez
#   snakemake -c1                    # cadeia (alvo "cadeia": scripts/)
#   snakemake -c1 analises           # verificações independentes (curva m(d) e caixa de fluxo)
#   snakemake -c1 figuras            # dados das figuras + figuras do artigo e do relatório
#   snakemake -c1 tudo               # tudo acima
#   snakemake -n figuras             # só mostra o que rodaria, sem rodar
#   snakemake --dag cadeia | dot -Tpdf > dag.pdf    # desenha o grafo
#   python scripts/marcar_etapas_feitas.py           # 1ª vez numa máquina que já tem os resultados
#
# Cada etapa é um script. Uma etapa roda de novo quando o próprio script, o seu YAML em config/
# ou uma etapa de que ela depende mudou. Mudanças em src/derretimento_basal/ não disparam nada
# sozinhas (atingiriam quase tudo): use  snakemake -c1 --forcerun <etapa>  para refazer a partir
# de uma etapa.
#
# A conclusão de cada etapa é marcada em logs/etapas/<etapa>.ok (com a hora), e a saída do script
# vai para logs/etapas/<etapa>.log. Os produtos de verdade continuam onde os scripts os gravam
# (<lingua_data>/interim, outputs/). As figuras do artigo declaram os PDFs como saída.
#
# As entradas que vêm do irmão (base ATL06, geometria da caixa, grades auxiliares) ficam fora:
# não são produzidas aqui. Os identificadores do pré-registro (L02…L13) de cada etapa estão no
# comentário ao lado e em docs/MAPA_ETAPAS.md.
#
# Várias etapas guardam caches em <lingua_data>/interim e só os refazem se não existirem (por
# exemplo L4_segmentos.parquet, L5c_x21.parquet, L9_celulas_*.csv). Para refazer de verdade,
# apague o cache além de usar --forcerun.
#
# Para conferir que uma mudança de código não alterou resultados: rode e veja
#   git diff --stat outputs/tables

import os

RSCRIPT = os.environ.get("RSCRIPT", "Rscript")
OK = "logs/etapas/{}.ok"
# A marca guarda a hora da execução. Vazia, ela teria sempre o mesmo conteúdo, e o Snakemake (>= 8.16)
# ignora a data de arquivos pequenos cujo conteúdo não mudou: refazer uma etapa não avisaria as seguintes.
MARCA = 'python -c "import datetime; print(datetime.datetime.now().isoformat())" > {output}'


# etapa: (script, [etapas de que depende], arquivo de config/ ou None, argumentos)
ETAPAS = {
    # --- preparo da base
    "mascarar_gelo_coerente": ("scripts/preparo/mascarar_gelo_coerente.py", [], "preparo", ""),                       # L02
    "montar_base_atl06": ("scripts/preparo/montar_base_atl06.py", [], None, ""),                                       # L06a
    # --- erro da espessura hidrostática contra o radar
    "avaliar_erro_hidrostatico": ("scripts/erro_hidrostatico/avaliar_erro_hidrostatico.py", [], "erro_hidrostatico", ""),   # L03
    "avaliar_erro_hidrostatico_coerente": ("scripts/erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py", ["avaliar_erro_hidrostatico"], "erro_hidrostatico", ""),   # L03b
    # --- derretimento lagrangiano 2019-2024
    "estimar_derretimento_lingua": ("scripts/derretimento/estimar_derretimento_lingua.py", ["mascarar_gelo_coerente", "avaliar_erro_hidrostatico_coerente"], None, ""),   # L05 (com o estágio L04)
    "estimar_derretimento_origem_periodo": ("scripts/derretimento/estimar_derretimento_origem_periodo.py", ["mascarar_gelo_coerente", "estimar_derretimento_lingua"], "derretimento", ""),   # L05c
    "cruzar_linha_aterramento": ("scripts/derretimento/cruzar_linha_aterramento.py", ["mascarar_gelo_coerente", "estimar_derretimento_lingua"], "derretimento", ""),   # L09
    # --- base 2019-2026 e derretimento por período
    "montar_base_espessura": ("scripts/preparo/montar_base_espessura.py", ["montar_base_atl06", "avaliar_erro_hidrostatico_coerente", "estimar_derretimento_lingua"], "preparo", ""),   # L10
    "estimar_derretimento_por_periodo": ("scripts/derretimento/estimar_derretimento_por_periodo.py", ["mascarar_gelo_coerente", "montar_base_espessura"], "derretimento", ""),   # L11
    # --- verificações independentes
    "comparar_metodos_derretimento": ("analises/verificacao_independente/comparar_metodos_derretimento.py", ["mascarar_gelo_coerente", "estimar_derretimento_lingua", "estimar_derretimento_origem_periodo"], "verificacao_independente", ""),   # L08
    "dividir_caixa_fluxo": ("analises/verificacao_independente/dividir_caixa_fluxo.py", [], "caixa_fluxo", ""),   # L13
    # --- dados das figuras
    "exportar_tabelas_derivadas": ("figuras/dados/exportar_tabelas_derivadas.py", ["estimar_derretimento_lingua", "comparar_metodos_derretimento", "estimar_derretimento_por_periodo"], None, ""),   # L90
}
# variáveis de ambiente da execução registrada
AMBIENTE = {"dividir_caixa_fluxo": "CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50 "}

CADEIA = [
    "mascarar_gelo_coerente", "montar_base_atl06", "avaliar_erro_hidrostatico",
    "avaliar_erro_hidrostatico_coerente", "estimar_derretimento_lingua",
    "estimar_derretimento_origem_periodo", "cruzar_linha_aterramento", "montar_base_espessura",
    "estimar_derretimento_por_periodo",
]
ANALISES = ["comparar_metodos_derretimento", "dividir_caixa_fluxo"]

# figura do artigo: (script R, etapas que geram os dados)
FIGURAS = {
    "Fig1": ("figuras/artigo/fig1_derretimento_lingua.R", ["mascarar_gelo_coerente", "estimar_derretimento_lingua", "exportar_tabelas_derivadas"]),
    "Fig2": ("figuras/artigo/fig2_derretimento_periodos.R", ["estimar_derretimento_origem_periodo"]),
    "Fig3": ("figuras/artigo/fig3_metodos_alternativos.R", ["comparar_metodos_derretimento", "exportar_tabelas_derivadas"]),
    "Fig4": ("figuras/artigo/fig4_derretimento_periodos_2026.R", ["estimar_derretimento_por_periodo", "exportar_tabelas_derivadas"]),
}
R_COMUM = ["figuras/lib/comum.R", "figuras/lib/style_earthsci.R", "figuras/lib/mapas_base.R"]


rule cadeia:
    default_target: True
    input: [OK.format(e) for e in CADEIA]


rule analises:
    input: [OK.format(e) for e in ANALISES]


rule figuras:
    input:
        [f"outputs/figures/artigo/{f}.pdf" for f in FIGURAS],
        OK.format("desenhar_figuras_relatorio"),


rule tudo:
    input: rules.cadeia.input, rules.analises.input, rules.figuras.input


for _nome, (_script, _deps, _cfg, _args) in ETAPAS.items():
    rule:
        name: _nome
        input:
            script=_script,
            config=[f"config/{_cfg}.yaml"] if _cfg else [],
            deps=[OK.format(d) for d in _deps],
        params: args=_args, amb=AMBIENTE.get(_nome, "")
        output: OK.format(_nome)
        log: f"logs/etapas/{_nome}.log"
        shell: "{params.amb}python {input.script} {params.args} > {log} 2>&1 && " + MARCA


for _fig, (_r, _deps) in FIGURAS.items():
    rule:
        name: f"figura_{_fig}"
        input:
            script=_r,
            comum=R_COMUM,
            deps=[OK.format(d) for d in _deps],
        output: f"outputs/figures/artigo/{_fig}.pdf"
        log: f"logs/etapas/figura_{_fig}.log"
        shell: f'"{RSCRIPT}" {{input.script}} > {{log}} 2>&1'


rule desenhar_figuras_relatorio:
    input:
        script="figuras/relatorio/desenhar_figuras_relatorio.py",
        deps=[OK.format(e) for e in CADEIA + ANALISES + ["exportar_tabelas_derivadas"]],
    output: OK.format("desenhar_figuras_relatorio")
    log: "logs/etapas/desenhar_figuras_relatorio.log"
    shell: "python {input.script} > {log} 2>&1 && " + MARCA
