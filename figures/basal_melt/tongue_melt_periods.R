# tongue_melt_periods - Tongue basal melt with parcel origin at the start of each period (data: L05c).
# (a) mean per distance band in 2019.0-2021.5 and 2021.5-2024.0 (+-sigma, RGT-group jackknife), with
#     the L03b correction and <H div v> from the period velocity; open symbols: no correction;
# (b) change p2 - p1 with +-2 sigma in the four versions (correction x velocity field); TEIS as control.
# Run from the repository root: Rscript figures/basal_melt/tongue_melt_periods.R
source("figures/lib/setup.R")
ord <- c("0–5 km", "5–10 km", "10–20 km", "≥20 km", "toda (d ≥ 0)")
rot <- c("0–5 km" = "0–5 km", "5–10 km" = "5–10 km", "10–20 km" = "10–20 km", "≥20 km" = "≥20 km",
         "toda (d ≥ 0)" = "Whole tongue", "TEIS" = "TEIS (control)")
fx <- read_csv(file.path(TL, "L5c_faixas.csv"), show_col_types = FALSE) %>%
  filter(divergencia == "periodo") %>%
  mutate(grupo = ifelse(regiao == "teis", "TEIS", faixa)) %>%
  filter(grupo %in% c(ord, "TEIS")) %>%
  mutate(grupo = factor(rot[grupo], rot),
         periodo = recode(periodo, p1 = "2019.0–2021.5", p2 = "2021.5–2024.0"),
         correcao = recode(correcao, com = "With L3b correction", sem = "No correction"))
pa <- ggplot(fx, aes(grupo, m, colour = periodo, shape = correcao)) +
  geom_hline(yintercept = 0, linewidth = 0.25, colour = "grey50") +
  geom_pointrange(aes(ymin = m - sig_jk, ymax = m + sig_jk), size = 0.25, linewidth = 0.35,
                  position = position_dodge(width = 0.6)) +
  scale_colour_manual(values = c("2019.0–2021.5" = "#0072B2", "2021.5–2024.0" = "#D55E00"), name = NULL) +
  scale_shape_manual(values = c("With L3b correction" = 16, "No correction" = 1), name = NULL) +
  scale_y_continuous("Mean basal melt (m yr⁻¹)", labels = lab_minus()) + scale_x_discrete(NULL) +
  theme_natsci() + labs(tag = "a") +
  theme(legend.position = "bottom", legend.box = "horizontal", legend.margin = margin(-4, 0, 0, 0))
d <- read_csv(file.path(TL, "L5c_delta.csv"), show_col_types = FALSE) %>%
  mutate(grupo = ifelse(regiao == "teis", "TEIS", faixa)) %>% filter(grupo %in% c(ord, "TEIS")) %>%
  mutate(grupo = factor(rot[grupo], rot),
         versao = paste(recode(correcao, com = "corrected", sem = "uncorrected"),
                        recode(divergencia, periodo = "period velocity", comum = "common velocity"), sep = ", "))
pb <- ggplot(d, aes(grupo, delta, colour = versao)) +
  geom_hline(yintercept = 0, linewidth = 0.25, colour = "grey50") +
  geom_pointrange(aes(ymin = delta - 2 * sig_delta, ymax = delta + 2 * sig_delta), size = 0.25,
                  linewidth = 0.35, position = position_dodge(width = 0.7)) +
  scale_colour_manual(values = c("corrected, period velocity" = "black", "corrected, common velocity" = "grey55",
                                 "uncorrected, period velocity" = "#CC79A7", "uncorrected, common velocity" = "#E69F00"),
                      name = NULL) +
  scale_y_continuous("Change 2021.5–2024.0 minus 2019.0–2021.5 (m yr⁻¹, ±2σ)", labels = lab_minus()) +
  scale_x_discrete("Distance downstream of grounding line (parcel median)") +
  theme_natsci() + labs(tag = "b") +
  theme(legend.position = c(0.2, 0.86), legend.key.height = unit(3, "mm"))
save_natsci(pa / pb, file.path(FL, "tongue_melt_periods"), width_mm = 183, height_mm = 170)
