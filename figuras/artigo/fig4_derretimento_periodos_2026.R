# Fig. 4: derretimento basal lagrangiano por período 2019-2026 (dados: derretimento por período).
# Faixas finas de distância; cheio = com a correção de espessura, vazado = sem correção; barras = +-2 sigma
# (jackknife em RGT). Faixas < 3 km são a zona de flexão, onde a espessura hidrostática não vale (sombreado).
# Dados: outputs/figures/dados/derretimento_periodo_faixas.csv.
# Uso (da raiz do repositório): Rscript figuras/artigo/fig4_derretimento_periodos_2026.R
source("figuras/lib/comum.R")
F <- read_csv(file.path(DADOS, "derretimento_periodo_faixas.csv"), show_col_types = FALSE)
fx <- c("0–1 km" = 0.5, "1–2 km" = 1.5, "2–3 km" = 2.5, "3–5 km" = 4, "5–8 km" = 6.5, "8–12 km" = 10, "12–20 km" = 16)
P <- F %>% filter(faixa %in% names(fx), periodo != "total") %>%
  mutate(d = fx[faixa], periodo = recode(periodo, p1 = "2019.0–2021.5", p2 = "2021.5–2024.0", p3 = "2024.0–2026.7"),
         setor = recode(setor, tronco = "Main trunk", TEIS = "TEIS"),
         d = d + c("2019.0–2021.5" = -0.25, "2021.5–2024.0" = 0, "2024.0–2026.7" = 0.25)[periodo])
cores <- c("2019.0–2021.5" = "#0072B2", "2021.5–2024.0" = "#009E73", "2024.0–2026.7" = "#D55E00")
graf <- function(s, tg, ylim) {
  q <- P %>% filter(setor == s)
  ggplot(q, aes(d, m, colour = periodo)) +
    annotate("rect", xmin = 0, xmax = 3, ymin = -Inf, ymax = Inf, fill = "grey92") +
    annotate("text", x = 1.5, y = ylim[2], label = "flexure zone", size = 2, family = FONT, colour = "grey40", vjust = 1) +
    geom_hline(yintercept = 0, linewidth = 0.25, colour = "grey50") +
    geom_linerange(data = q %>% filter(correcao == "com"), aes(ymin = m - 2 * sig_jk, ymax = m + 2 * sig_jk), linewidth = 0.4) +
    geom_line(data = q %>% filter(correcao == "com"), linewidth = 0.5) +
    geom_point(data = q %>% filter(correcao == "com"), size = 1.3) +
    geom_point(data = q %>% filter(correcao == "sem"), size = 1.3, shape = 1) +
    scale_colour_manual(values = cores, name = NULL) +
    scale_x_continuous("Distance downstream of grounding line (km)", breaks = c(0, 3, 5, 8, 12, 20)) +
    scale_y_continuous("Basal melt (m yr⁻¹, ±2σ)", labels = lab_minus()) +
    coord_cartesian(ylim = ylim, xlim = c(0, 20)) + theme_natsci() + labs(tag = tg, subtitle = s) +
    theme(legend.position = "top")
}
pa <- graf("Main trunk", "a", c(-40, 170)); pb <- graf("TEIS", "b", c(-40, 80))
save_natsci((pa | pb) + plot_layout(guides = "collect") & theme(legend.position = "top"),
            file.path(FIG, "artigo", "Fig4"), width_mm = 183, height_mm = 90)
