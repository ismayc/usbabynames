# Draws the README figure. Install the package first, then run from the package
# root: Rscript data-raw/readme-plot.R

library(usbabynames)
library(ggplot2)

chester <- subset(babynames, name == "Chester" & sex == "M")
labs <- c("Boys named Chester", "Per 100,000 boys with a Social Security record")
d <- rbind(
  data.frame(year = chester$year, value = chester$n, panel = labs[1]),
  data.frame(year = chester$year, value = chester$prop * 1e5, panel = labs[2])
)
d$panel <- factor(d$panel, labs)
peak <- do.call(rbind, lapply(split(d, d$panel), function(x) x[which.max(x$value), ]))
last <- d[d$year == 2025, ]
pts <- rbind(peak, last)
pts$label <- paste0(pts$year, ": ", format(round(pts$value), big.mark = ",", trim = TRUE))

p <- ggplot(d, aes(year, value)) +
  geom_line(color = "#1f5f8b", linewidth = 0.9) +
  geom_point(data = pts, color = "#c8501e", size = 2.4) +
  geom_text(data = pts, aes(label = label), vjust = -1, size = 4,
            hjust = ifelse(pts$year == 2025, 1, 0.5)) +
  facet_wrap(~panel, ncol = 1, scales = "free_y") +
  scale_x_continuous(breaks = seq(1880, 2020, 20)) +
  scale_y_continuous(labels = scales::label_comma(), limits = c(0, NA),
                     expand = expansion(mult = c(0.02, 0.18))) +
  labs(title = "Chester peaked around 1920 and has edged up since 2021",
       x = "Year of birth", y = NULL,
       caption = "Source: Social Security Administration, via usbabynames. Early years cover only part of births.") +
  theme_minimal(base_size = 13) +
  theme(panel.grid.minor = element_blank(), plot.title.position = "plot",
        strip.text = element_text(hjust = 0, face = "bold"),
        plot.caption = element_text(color = "grey40", size = 9))
ggsave("man/figures/README-chester.png", p, width = 8, height = 6.5, dpi = 150, bg = "white")
