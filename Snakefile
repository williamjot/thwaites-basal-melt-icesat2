# Ordem e dependências entre as etapas (identificadores de docs/MAPA_ETAPAS.md).
#
# Só descreve a ordem: cada regra roda o script da etapa e declara como entrada a saída da etapa
# da qual depende. Não substitui o cabeçalho de cada script (opções, variáveis de ambiente) e não
# foi executado. Entradas que vêm do repositório irmão (ATL06, geometria da caixa) ficam de fora:
# não são produzidas aqui.
#
# Uso, da raiz do repositório, com config/paths.yaml preenchido:
#     snakemake -n          # só mostra o plano
configfile: "config/paths.yaml"

INT = config["lingua_data"] + "/interim"
TAB = "results/tables"

rule todas:
    input:
        TAB + "/L11_delta.csv",
        TAB + "/L13/caixa_resumo_L13.csv",
        TAB + "/L8_curva_delta.csv",
        TAB + "/L9_faixas.csv",

rule L02:
    output: INT + "/L2_celulas.parquet", TAB + "/L2_resumo.csv"
    shell: "python workflow/preparo/mascarar_gelo_coerente.py"

rule L06a:
    output: INT + "/L6a_atl06.parquet"
    shell: "python workflow/preparo/montar_base_atl06.py"

rule L03:
    output: INT + "/L3_pontos.parquet", TAB + "/L3_curva.csv"
    shell: "python workflow/erro_hidrostatico/avaliar_erro_hidrostatico.py"

rule L03b:
    input: INT + "/L3_pontos.parquet"
    output: TAB + "/L3b_curva.csv"
    shell: "python workflow/erro_hidrostatico/avaliar_erro_hidrostatico_coerente.py"

rule L05:
    input: INT + "/L2_celulas.parquet", TAB + "/L3b_curva.csv"
    output: INT + "/L4_segmentos.parquet", TAB + "/L5_faixas_total.csv"
    shell: "python workflow/derretimento/estimar_derretimento_lingua.py"

rule L05c:
    input: INT + "/L2_celulas.parquet", INT + "/L4_segmentos.parquet"
    output: TAB + "/L5c_delta.csv"
    shell: "python workflow/derretimento/estimar_derretimento_origem_periodo.py"

rule L08:
    input: INT + "/L2_celulas.parquet", TAB + "/L5c_delta.csv"
    output: TAB + "/L8_curva_delta.csv"
    shell: "python workflow/derretimento/comparar_metodos_derretimento.py"

rule L09:
    input: TAB + "/L5c_delta.csv"
    output: TAB + "/L9_faixas.csv"
    shell: "python workflow/derretimento/cruzar_linha_aterramento.py"

rule L10:
    input: INT + "/L6a_atl06.parquet", INT + "/L2_celulas.parquet", INT + "/L4_segmentos.parquet", TAB + "/L3b_curva.csv"
    output: INT + "/L10_segmentos.parquet", INT + "/L10_celulas.parquet"
    shell: "python workflow/preparo/montar_base_espessura.py"

rule L11:
    input: INT + "/L10_segmentos.parquet", INT + "/L10_celulas.parquet", INT + "/L2_celulas.parquet", TAB + "/L9_faixas.csv"
    output: TAB + "/L11_delta.csv"
    shell: "python workflow/derretimento/estimar_derretimento_por_periodo.py"

rule L13:
    output: TAB + "/L13/caixa_resumo_L13.csv"
    shell: "CAIXA_PORTA_MEDIDA=1 CAIXA_NBOOT=50 python workflow/caixa_fluxo/dividir_caixa_fluxo.py"

rule L90:
    input: TAB + "/L11_faixas.csv", TAB + "/L8_curva.csv", TAB + "/L8_caixa.csv"
    output: TAB + "/L5_faixas_total_lingua.csv", TAB + "/L5_faixas_lingua_sensibilidade.csv", TAB + "/L5b_periodos_lingua.csv"
    shell: "python workflow/exportacao/exportar_tabelas_derivadas.py"
