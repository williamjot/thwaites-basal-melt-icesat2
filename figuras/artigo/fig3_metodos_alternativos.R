# Fig. 3: derretimento basal da língua por duas rotas independentes (dados: métodos alternativos).
# (a) células lagrangianas (total 2019-24, com correção) contra a distância à linha; ajuste
#     m(d) = m_inf + A exp(-d/L); tracejado = extrapolação abaixo de 2 km;
# (b) caixa de fluxo euleriana (0 < d <= 5 km, H medido) contra a média lagrangiana no mesmo setor e faixa.
# Dados: outputs/figures/dados/metodos_alternativos_celulas.csv, metodos_alternativos_curva.csv, metodos_alternativos_caixa.csv.
# Uso (da raiz do repositório): Rscript figuras/artigo/fig3_metodos_alternativos.R
source("figuras/lib/comum.R")
C <- read_csv(file.path(DADOS, "metodos_alternativos_celulas.csv"), show_col_types = FALSE) %>% filter(d >= 0, d <= 45)
K <- read_csv(file.path(DADOS, "metodos_alternativos_curva.csv"), show_col_types = FALSE) %>% filter(periodo == "total", correcao == "com")
B <- read_csv(file.path(DADOS, "metodos_alternativos_caixa.csv"), show_col_types = FALSE)
dd <- seq(0, 45, 0.1)
cur <- tibble(d = dd, m = K$m_inf + K$A * exp(-dd / K$L), extrap = dd < 2)
pa <- ggplot(C, aes(d, m_p)) +
  geom_hline(yintercept = 0, linewidth = 0.25, colour = "grey50") +
  geom_point(size = 0.6, alpha = 0.35, colour = "grey30") +
  geom_line(data = cur %>% filter(!extrap), aes(d, m), colour = "#D55E00", linewidth = 0.8) +
  geom_line(data = cur %>% filter(d <= 2.05), aes(d, m), colour = "#D55E00", linewidth = 0.8, linetype = 2) +
  annotate("text", x = 44, y = 230, hjust = 1, vjust = 1, size = 2.2, family = FONT,
           label = sprintf("m(d) = %.0f + %.0f exp(−d / %.1f km)\nL = %.1f ± %.1f km; mean 0–20 km = %.0f ± %.0f m/yr\ndashed: extrapolation (no cells < 2 km)",
                           K$m_inf, K$A, K$L, K$L, K$sig_L, K$m_0_20, K$sig_m_0_20)) +
  coord_cartesian(ylim = c(-100, 230)) +
  scale_x_continuous("Parcel median distance downstream of grounding line (km)") +
  scale_y_continuous("Basal melt, Lagrangian cells (m yr⁻¹)", labels = lab_minus()) +
  theme_natsci() + labs(tag = "a")
Bl <- bind_rows(
  B %>% filter(correcao == "com") %>% transmute(setor, metodo = "Eulerian flux box", m = m_caixa, s = sig_m_caixa),
  B %>% transmute(setor, metodo = ifelse(correcao == "com", "Lagrangian, corrected H", "Lagrangian, uncorrected H"),
                  m = m_lagrangiano, s = sig_m_lagrangiano)) %>%
  mutate(setor = recode(setor, tronco = "Main trunk", TEIS = "TEIS + east"))
pb <- ggplot(Bl, aes(setor, m, colour = metodo)) +
  geom_pointrange(aes(ymin = m - 2 * s, ymax = m + 2 * s), position = position_dodge(width = 0.5), size = 0.35) +
  scale_colour_manual(values = c("Eulerian flux box" = "black", "Lagrangian, corrected H" = "#D55E00",
                                 "Lagrangian, uncorrected H" = "#0072B2"), name = NULL) +
  scale_y_continuous("Basal melt, 0 < d ≤ 5 km (m yr⁻¹, ±2σ)", limits = c(0, NA)) + scale_x_discrete(NULL) +
  theme_natsci() + labs(tag = "b") + theme(legend.position = "top", legend.direction = "vertical",
                                           legend.key.height = unit(3, "mm"))
save_natsci((pa | pb) + plot_layout(widths = c(1.6, 1)), file.path(FIG, "artigo", "Fig3"), width_mm = 183, height_mm = 95)
