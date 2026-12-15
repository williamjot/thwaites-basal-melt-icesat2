# Map helpers shared by the figure scripts (polar stereographic, EPSG:3031, coordinates in km).

# Hillshade of REMA at 1 km (recursos/relevo_1km.csv: x_km, y_km, hs), drawn as a raster annotation.
.relevo <- NULL
camada_relevo <- function(alpha_dados = TRUE) {
  if (is.null(.relevo)) {
    r <- read_csv(file.path(RECURSOS, "relevo_1km.csv"), show_col_types = FALSE)
    xs <- sort(unique(r$x_km)); ys <- sort(unique(r$y_km), decreasing = TRUE)
    M <- matrix(NA_real_, length(ys), length(xs))
    M[cbind(match(r$y_km, ys), match(r$x_km, xs))] <- r$hs
    M <- pmin(pmax((M - 0.35) / 0.65, 0), 1)                      # contrast stretch
    img <- matrix(grDevices::grey(0.55 + 0.4 * ifelse(is.na(M), 1, M)), nrow(M))
    img[is.na(M)] <- grDevices::grey(0.78)                        # outside REMA
    .relevo <<- list(img = as.raster(img), x = range(xs) + c(-0.5, 0.5), y = range(ys) + c(-0.5, 0.5))
  }
  annotation_raster(.relevo$img, .relevo$x[1], .relevo$x[2], .relevo$y[1], .relevo$y[2], interpolate = TRUE)
}

# Theme for maps without axis labels (scale bar and graticule drawn in the panel).
tema_mapa_grande <- function() {
  theme_natsci() + theme(axis.text = element_blank(), axis.text.x = element_blank(),
                         axis.text.y = element_blank(), axis.title = element_blank(),
                         legend.position = "right", plot.margin = margin(2, 2, 2, 2))
}

# Writes the data behind a figure next to it (<stem>_source.csv).
fonte_csv <- function(df, stem) write_csv(df, paste0(stem, "_source.csv"))
