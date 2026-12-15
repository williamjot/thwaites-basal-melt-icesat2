# Funções comuns às figuras: estilo, caminhos e camadas de mapa.
# Os scripts rodam da raiz do projeto, por exemplo: Rscript figuras/artigo/fig1_derretimento_lingua.R
# Entradas: CSV de outputs/figures/dados (gravados por figuras/dados/exportar_tabelas_derivadas.py)
# e outputs/tables. Cada figura grava outputs/figures/artigo/FigN.pdf (e .svg, _preview.png).
suppressPackageStartupMessages({
  library(ggplot2); library(patchwork); library(dplyr); library(tidyr); library(readr); library(sf)
})
source("figuras/lib/style_earthsci.R")
source("figuras/lib/mapas_base.R")

DADOS <- "outputs/figures/dados"   # dados das figuras (CSV)
TAB <- "outputs/tables"            # tabelas de resultado
FIG <- "outputs/figures"           # figuras
RECURSOS <- "recursos"             # arquivos estáticos copiados do irmão (recursos/ORIGEM.md)
dir.create(file.path(FIG, "artigo"), showWarnings = FALSE, recursive = TRUE)
