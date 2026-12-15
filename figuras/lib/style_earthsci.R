# ==============================================================================
# style_natsci.R — Unified Nature-Family Visual Style & Statistical Helpers in R
# Part of natsci-figures-r (MIT License)
# Requires: ggplot2, patchwork, dplyr, tidyr, tibble, scales, viridisLite,
#           RColorBrewer, svglite, ragg
# ==============================================================================

suppressPackageStartupMessages({
  library(ggplot2)
  library(patchwork)
  library(dplyr)
  library(tidyr)
  library(tibble)
  library(scales)
})

FONT <- "Arial"
FS <- 7.0
LW_FRAME <- 0.45
GREY_NOTE <- "grey48"

# ---- Core theme: full frame, clean white canvas, no gridlines ----
theme_natsci <- function(base = FS, family = FONT) {
  theme_classic(base_size = base, base_family = family) +
    theme(
      panel.border = element_rect(fill = NA, colour = "black", linewidth = LW_FRAME),
      axis.line = element_blank(),
      axis.ticks = element_blank(),
      axis.ticks.length = unit(0, "mm"),
      axis.text = element_text(size = base, colour = "black"),
      axis.text.x = element_text(margin = margin(t = 2.4)),
      axis.text.y = element_text(margin = margin(r = 2.4)),
      axis.text.y.right = element_text(margin = margin(l = 2.4)),
      axis.text.x.top = element_text(margin = margin(b = 2.4)),
      axis.title = element_text(size = base + 0.6, colour = "black"),
      legend.key = element_blank(),
      legend.background = element_rect(fill = alpha("white", 0.92), colour = NA),
      legend.text = element_text(size = base - 0.5, colour = "black"),
      legend.title = element_text(size = base - 0.3, colour = "black"),
      legend.key.size = unit(3.0, "mm"),
      legend.spacing.y = unit(0.6, "mm"),
      strip.background = element_blank(),
      strip.text = element_text(size = base, face = "bold", hjust = 0),
      plot.tag = element_text(size = 9.5, face = "bold"),
      plot.margin = margin(3, 4, 3, 3),
      panel.grid = element_blank()
    )
}

# Variant for faceted plots or spatial maps using native inward ticks
theme_natsci_native_ticks <- function(base = FS, family = FONT) {
  theme_natsci(base, family) +
    theme(
      axis.ticks = element_line(linewidth = 0.35, colour = "black"),
      axis.ticks.length = unit(-1.1, "mm")
    )
}

# Variant for clean conceptual 2D/3D schematics (no axes or frame clutter)
theme_schematic <- function(base = FS, family = FONT, framed = TRUE) {
  theme_void(base_size = base, base_family = family) +
    theme(
      panel.background = element_rect(fill = "white", colour = NA),
      panel.border = if (framed) element_rect(fill = NA, colour = "black", linewidth = LW_FRAME) else element_blank(),
      plot.tag = element_text(size = 9.5, face = "bold"),
      plot.margin = margin(3, 4, 3, 3)
    )
}

# ---- Four-sided inward major/minor ticks with equal physical length ----
# W, H: approximate panel width and height in mm
ticks_in <- function(xlim, ylim, xmaj, ymaj, xmin = NULL, ymin = NULL,
                     W = 65, H = 55, Lmaj = 1.4, Lmin = 0.75, lw = 0.38, clip = "on") {
  dy <- function(L) L / H * diff(ylim)
  dx <- function(L) L / W * diff(xlim)
  xmaj <- xmaj[xmaj > xlim[1] & xmaj < xlim[2]]
  ymaj <- ymaj[ymaj > ylim[1] & ymaj < ylim[2]]
  xmin <- setdiff(xmin[xmin > xlim[1] & xmin < xlim[2]], xmaj)
  ymin <- setdiff(ymin[ymin > ylim[1] & ymin < ylim[2]], ymaj)
  seg <- function(x, y, xe, ye) {
    annotate("segment", x = x, y = y, xend = xe, yend = ye,
             linewidth = lw, colour = "black", lineend = "butt")
  }
  out <- list()
  for (s in list(list(v = xmaj, L = Lmaj), list(v = xmin, L = Lmin))) {
    if (length(s$v)) {
      out <- c(out,
               seg(s$v, ylim[1], s$v, ylim[1] + dy(s$L)),
               seg(s$v, ylim[2], s$v, ylim[2] - dy(s$L)))
    }
  }
  for (s in list(list(v = ymaj, L = Lmaj), list(v = ymin, L = Lmin))) {
    if (length(s$v)) {
      out <- c(out,
               seg(xlim[1], s$v, xlim[1] + dx(s$L), s$v),
               seg(xlim[2], s$v, xlim[2] - dx(s$L), s$v))
    }
  }
  c(out, list(coord_cartesian(xlim = xlim, ylim = ylim, expand = FALSE, clip = clip)))
}

# ---- Colourblind-safe palettes ----
# Okabe-Ito categorical palette (up to 8 high-contrast colours)
pal_okabe <- function(n = 7) {
  cols <- c("#0072B2", "#D55E00", "#009E73", "#CC79A7", "#E69F00", "#56B4E9", "#272727", "#F0E442")
  cols[seq_len(min(n, length(cols)))]
}

# Perceptual sequential palette (light -> dark)
pal_seq <- function(n = 256, option = "magma") {
  if (option == "viridis") return(rev(viridisLite::viridis(n, begin = 0.08, end = 0.96)))
  if (option == "cividis") return(rev(viridisLite::cividis(n, begin = 0.05, end = 0.96)))
  rev(viridisLite::magma(n, begin = 0.08, end = 0.97))
}

# Diverging palette centred on zero (blue = negative, red = positive; rev = TRUE flips)
pal_div <- function(n = 256, rev = FALSE) {
  p <- RColorBrewer::brewer.pal(11, "RdBu")[11:1]
  p <- grDevices::colorRampPalette(p)(n)
  if (rev) base::rev(p) else p
}

colourbar_nat <- function(title, height_mm = 34, ...) {
  guide_colourbar(
    title = title, title.position = "right",
    title.theme = element_text(angle = 90, size = FS, family = FONT, hjust = 0.5),
    barwidth = unit(2.5, "mm"), barheight = unit(height_mm, "mm"),
    frame.colour = "black", frame.linewidth = 0.38,
    ticks.colour = "black", ticks.linewidth = 0.38, ...
  )
}

scale_fill_anom <- function(lim, name, rev = FALSE, height_mm = 34, ...) {
  scale_fill_gradientn(
    colours = pal_div(256, rev = rev),
    limits = c(-lim, lim),
    oob = scales::squish,
    name = name,
    guide = colourbar_nat(name, height_mm = height_mm),
    ...
  )
}

# ---- Typography, annotations, halo text, slope angle ----
fmt_num <- function(v, digits = 1, decimal_mark = ".") {
  gsub("-", "\u2212", formatC(v, format = "f", digits = digits, decimal.mark = decimal_mark))
}

lab_minus <- function(digits = NULL, decimal_mark = ".") {
  function(v) {
    vapply(v, function(x) {
      if (is.na(x)) return(NA_character_)
      d <- if (is.null(digits)) {
        if (abs(x - round(x)) < 1e-9) 0 else if (abs(x * 10 - round(x * 10)) < 1e-9) 1 else 2
      } else digits
      fmt_num(x, d, decimal_mark)
    }, "")
  }
}

note <- function(x, y, label, hjust = 0.5, vjust = 0.5, size = 2.35,
                 angle = 0, colour = GREY_NOTE, ...) {
  annotate("text", x = x, y = y, label = label, hjust = hjust, vjust = vjust,
           size = size, angle = angle, family = FONT, colour = colour, lineheight = 0.92, ...)
}

note_arrow <- function(x, y, xend, yend, curv = 0.22, colour = GREY_NOTE,
                       lw = 0.45, len_mm = 1.35, type = "open") {
  annotate("curve", x = x, y = y, xend = xend, yend = yend, curvature = curv,
           colour = colour, linewidth = lw,
           arrow = arrow(length = unit(len_mm, "mm"), type = type, angle = 24))
}

halo_text <- function(data, mapping, size = 2.3, ux = 0.2, uy = 0.2, colour = "grey25", ...) {
  ang <- seq(0, 2 * pi, length.out = 17)[-17]
  c(
    lapply(ang, function(a) {
      geom_text(data = data, mapping = mapping, colour = "white", size = size, family = FONT,
                position = position_nudge(cos(a) * ux, sin(a) * uy), inherit.aes = FALSE, ...)
    }),
    list(geom_text(data = data, mapping = mapping, colour = colour, size = size, family = FONT,
                   inherit.aes = FALSE, ...))
  )
}

line_angle <- function(slope, xlim, ylim, W, H) {
  atan(slope * (H / diff(ylim)) / (W / diff(xlim))) * 180 / pi
}

# ---- Statistical helpers (autocorrelation-aware trend, FDR, Wilson CI) ----
trend_neff <- function(t, y, level = 0.95) {
  ok <- is.finite(t) & is.finite(y)
  t <- t[ok]; y <- y[ok]
  fit <- lm(y ~ t)
  e <- resid(fit); n <- length(e)
  r1 <- max(-0.95, min(0.95, as.numeric(stats::acf(e, lag.max = 1, plot = FALSE)$acf[2])))
  neff <- max(3, n * (1 - r1) / (1 + r1))
  se <- summary(fit)$coefficients[2, 2] * sqrt((n - 2) / (neff - 2))
  q <- qt(1 - (1 - level) / 2, df = neff - 2)
  tibble(slope = coef(fit)[2], intercept = coef(fit)[1],
         lo = coef(fit)[2] - q * se, hi = coef(fit)[2] + q * se,
         n = n, n_eff = neff, r1 = r1)
}

fdr_mask <- function(p, alpha_fdr = 0.10) {
  ok <- is.finite(p)
  out <- rep(FALSE, length(p))
  out[ok] <- p.adjust(p[ok], method = "BH") <= alpha_fdr
  out
}

wilson_ci <- function(x, n, z = 1.96) {
  p <- x / n
  d <- 1 + z^2 / n
  c0 <- (p + z^2 / (2 * n)) / d
  h <- z * sqrt(p * (1 - p) / n + z^2 / (4 * n^2)) / d
  tibble(p = p, lo = pmax(0, c0 - h), hi = pmin(1, c0 + h))
}

# ---- Journal-ready multi-format exporter ----
save_natsci <- function(plot, filename_stem, width_mm = 183, height_mm = 115,
                        dpi = 600, write_tiff = FALSE) {
  dir.create(dirname(filename_stem), showWarnings = FALSE, recursive = TRUE)
  w <- width_mm / 25.4
  h <- height_mm / 25.4

  svglite::svglite(paste0(filename_stem, ".svg"), width = w, height = h)
  print(plot); invisible(dev.off())
  svg <- readLines(paste0(filename_stem, ".svg"), warn = FALSE, encoding = "UTF-8")
  writeLines(gsub("Liberation Sans", "Arial", svg, fixed = TRUE),
             paste0(filename_stem, ".svg"), useBytes = TRUE)

  grDevices::cairo_pdf(paste0(filename_stem, ".pdf"), width = w, height = h, family = FONT)
  print(plot); invisible(dev.off())

  if (write_tiff) {
    ragg::agg_tiff(paste0(filename_stem, ".tiff"), width = w, height = h,
                   units = "in", res = dpi, compression = "lzw")
    print(plot); invisible(dev.off())
  }

  ragg::agg_png(paste0(filename_stem, "_preview.png"), width = w, height = h,
                units = "in", res = 300)
  print(plot); invisible(dev.off())
  message("Exported: ", filename_stem, " (.svg, .pdf, _preview.png",
          if (write_tiff) ", .tiff" else "", ")")
}

# Friendly aliases for earthsci-figures
theme_earthsci <- theme_natsci
save_earthsci  <- save_natsci
