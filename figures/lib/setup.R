# Shared setup for every figure script. Run the scripts from the repository root, e.g.
#   Rscript figures/melange/melange_2024.R
# Inputs are the CSV files in results/figure_data (written by the workflow steps) and
# results/tables; figures are written to results/figures as PDF and PNG preview.
suppressPackageStartupMessages({
  library(ggplot2); library(patchwork); library(dplyr); library(tidyr); library(readr); library(sf)
})
source("figures/lib/style_earthsci.R")
source("figures/lib/maps.R")

DL <- "results/figure_data"    # figure data (CSV)
TL <- "results/tables"         # result tables
FL <- "results/figures"        # output figures
RES <- "resources"             # static files from the companion project
dir.create(FL, showWarnings = FALSE, recursive = TRUE)
