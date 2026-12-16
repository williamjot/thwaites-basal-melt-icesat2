# Fig. 1: derretimento basal da língua (dados: máscara coerente e derretimento da língua).
# (a) derretimento basal lagrangiano 2019-2023 em células de 1 km nas posições de 2019, só gelo coerente;
# (b) derretimento por faixa de distância à linha InSAR, com e sem a correção de espessura e
#     por metades de RGT;
# (c) fração das células observadas da língua (v >= 1000 m/a, fora da TEIS) que são coerentes e
#     mélange/água, por ciclo com >= 500 células.
# Dados: outputs/figures/dados/lingua_*.csv; outputs/tables/derretimento_faixas_lingua_sensibilidade.csv.
# Uso (da raiz do repositório): Rscript figuras/artigo/fig1_derretimento_lingua.R
source("figuras/lib/comum.R")
LX <- c(-1600, -1505); LY <- c(-500, -440)
cel <- read_csv(file.path(DADOS, "lingua_celulas.csv"), show_col_types = FALSE)
gl <- read_csv(file.path(DADOS, "lingua_gl2019.csv"), show_col_types = FALSE)
c19 <- read_csv(file.path(DADOS, "lingua_coerente_2019.csv"), show_col_types = FALSE)
frac <- read_csv(file.path(DADOS, "lingua_fracao_coerente.csv"), show_col_types = FALSE) %>% filter(obs >= 500)
fx <- read_csv(file.path(TAB, "derretimento_faixas_lingua_sensibilidade.csv"), show_col_types = FALSE)
bh <- function(t) guide_colourbar(title = t, title.position = "top", title.hjust = 0.5,
  barwidth = unit(45, "mm"), barheight = unit(2.2, "mm"), frame.colour = "black",
  frame.linewidth = 0.3, ticks.colour = "black")
pa <- ggplot(cel, aes(x_km, y_km)) + camada_relevo() +
  geom_tile(data = c19, fill = "grey85", width = 1, height = 1) +
  geom_tile(aes(fill = m), width = 1, height = 1) +
  geom_path(data = gl, aes(x_km, y_km, group = id), colour = "black", linewidth = 0.35) +
  scale_fill_gradientn(colours = pal_div(256), limits = c(-100, 100), oob = scales::squish,
                       breaks = seq(-100, 100, 50), labels = lab_minus(), name = NULL,
                       guide = bh("Basal melt 2019–2023, Lagrangian (m yr⁻¹)")) +
  annotate("rect", xmin = LX[1] + 3, xmax = LX[1] + 8, ymin = LY[1] + 3, ymax = LY[1] + 3.8, fill = "black") +
  annotate("rect", xmin = LX[1] + 8, xmax = LX[1] + 13, ymin = LY[1] + 3, ymax = LY[1] + 3.8, fill = "white",
           colour = "black", linewidth = 0.25) +
  annotate("text", x = c(LX[1] + 3, LX[1] + 13), y = LY[1] + 5.5, label = c("0", "10 km"), size = 2, family = FONT) +
  annotate("text", x = LX[2] - 2, y = LY[2] - 2, hjust = 1, vjust = 1, size = 2, family = FONT,
           label = "grey: coherent ice in early 2019\nblack: InSAR grounding line 2019\ncells at 2019 parcel positions") +
  coord_equal(xlim = LX, ylim = LY, expand = FALSE) + tema_mapa_grande() + labs(tag = "a") +
  theme(legend.position = "bottom", legend.margin = margin(-2, 0, 0, 0))
ord <- c("<0", "0–5 km", "5–10 km", "10–20 km", "≥20 km")
f <- fx %>% filter(faixa %in% ord) %>% mutate(faixa = factor(faixa, ord))
pts <- bind_rows(
  f %>% filter(versao == "total") %>% transmute(faixa, valor = m_media, serie = "With thickness correction"),
  f %>% filter(versao == "semcorr") %>% transmute(faixa, valor = m_media, serie = "No correction"),
  f %>% filter(versao == "total") %>% transmute(faixa, valor = m_par, serie = "Even RGTs"),
  f %>% filter(versao == "total") %>% transmute(faixa, valor = m_impar, serie = "Odd RGTs"))
cor <- c("With thickness correction" = "black", "No correction" = "#D55E00", "Even RGTs" = "#0072B2", "Odd RGTs" = "#56B4E9")
shp <- c("With thickness correction" = 16, "No correction" = 17, "Even RGTs" = 1, "Odd RGTs" = 2)
pb <- ggplot(pts, aes(faixa, valor, colour = serie, shape = serie)) +
  geom_hline(yintercept = 0, linewidth = 0.25, colour = "grey50") +
  geom_point(size = 1.8, position = position_dodge(width = 0.5)) +
  scale_colour_manual(values = cor, name = NULL) + scale_shape_manual(values = shp, name = NULL) +
  scale_y_continuous("Mean basal melt (m yr⁻¹)", labels = lab_minus()) +
  scale_x_discrete("Distance downstream of grounding line (parcel median)") +
  theme_natsci() + labs(tag = "b") + theme(legend.position = c(0.75, 0.82), legend.key.height = unit(3, "mm"))
pc <- ggplot(frac %>% pivot_longer(c(coe, mel)) %>% mutate(name = recode(name, coe = "Coherent ice", mel = "Mélange / water")),
             aes(t, 100 * value, colour = name)) + geom_line(linewidth = 0.4) + geom_point(size = 1) +
  scale_colour_manual(values = c("Coherent ice" = "black", "Mélange / water" = "#D55E00"), name = NULL) +
  scale_x_continuous("Year", breaks = 2019:2024) +
  scale_y_continuous("Observed tongue cells (%)", limits = c(0, 100)) +
  theme(legend.position = c(0.7, 0.5)) +
  theme_natsci() + labs(tag = "c")
save_natsci(pa / (pb | pc) + plot_layout(heights = c(1.15, 1)), file.path(FIG, "artigo", "Fig1"),
            width_mm = 183, height_mm = 170)
