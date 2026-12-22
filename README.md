# usbabynames


<!-- README.md is built from README.qmd. Edit README.qmd, then render it. -->

US baby names from the Social Security Administration (SSA), 1880 to
2025, for R and Python. It is an updated version of Hadley Wickham’s
[babynames](https://github.com/hadley/babynames) package, whose data end
in 2017. The tables and columns keep their names, so old code needs only
a new `library()` line.

| Table | Rows | Contents |
|----|----|----|
| `babynames` | 2,181,032 | `year`, `sex`, `name`, `n`, and `prop`, for names with at least 5 uses, 1880 to 2025 |
| `applicants` | 292 | Applicants for a Social Security card by birth year and sex, 1880 to 2025 |
| `lifetables` | 30,240 | SSA cohort life tables for each birth year, 1900 to 2025 |
| `births` | 117 | Live births, 1909 to 2025 |

## R

Install from GitHub:

``` r
install.packages("remotes")
remotes::install_github("ismayc/usbabynames")
```

Children named Chester since 2020 (a name with fewer than 5 uses for a
sex in a year is not in the data):

``` r
library(usbabynames)

subset(babynames, name == "Chester" & year >= 2020)
```

    #> # A tibble: 6 × 5
    #>    year sex   name        n      prop
    #>   <dbl> <chr> <chr>   <int>     <dbl>
    #> 1  2020 M     Chester    99 0.0000534
    #> 2  2021 M     Chester    68 0.0000362
    #> 3  2022 M     Chester    94 0.0000501
    #> 4  2023 M     Chester    96 0.0000521
    #> 5  2024 M     Chester   102 0.0000550
    #> 6  2025 M     Chester   107 0.0000583

If the original babynames package is attached too, the one attached last
wins. Write `usbabynames::babynames` to be certain.

### Plot with ggplot2

This plot uses every year from 1880 to 2025, for boys.

``` r
library(ggplot2)

boys <- subset(babynames, name == "Chester" & sex == "M")
panels <- c("Boys named Chester", "Per 100,000 boys with a Social Security record")
chester <- data.frame(
  year = rep(boys$year, 2),
  value = c(boys$n, boys$prop * 1e5),
  panel = factor(rep(panels, each = nrow(boys)), panels)
)

# Label the peak of each panel, and the last year
is_peak <- chester$value == ave(chester$value, chester$panel, FUN = max)
points <- chester[is_peak | chester$year == 2025, ]
points$label <- paste0(points$year, ": ", scales::comma(points$value, 1))

p <- ggplot(chester, aes(year, value)) +
  geom_line(color = "#1f5f8b", linewidth = 0.9) +
  geom_point(data = points, color = "#c8501e", size = 2.4) +
  geom_text(aes(label = label), data = points, vjust = -1, size = 4,
            hjust = ifelse(points$year == 2025, 1, 0.5)) +
  facet_wrap(~panel, ncol = 1, scales = "free_y") +
  scale_x_continuous(breaks = seq(1880, 2020, 20)) +
  scale_y_continuous(labels = scales::comma, limits = c(0, NA),
                     expand = expansion(mult = c(0.02, 0.18))) +
  labs(title = "Chester peaked around 1920 and has edged up since 2021",
       x = "Year of birth", y = NULL,
       caption = "Source: Social Security Administration. Early years cover only part of births.") +
  theme_minimal(base_size = 13) +
  theme(panel.grid.minor = element_blank(), plot.title.position = "plot",
        strip.text = element_text(hjust = 0, face = "bold"))

ggsave("man/figures/README-chester.png", p, width = 8, height = 6.5,
       dpi = 150, bg = "white")
```

![Two line charts of boys named Chester by birth year, 1880 to 2025,
drawn with ggplot2. The count peaks at 3,698 in 1920 and is 107 in 2025.
The share peaks at 352 per 100,000 boys in 1918 and is 6 in
2025.](man/figures/README-chester.png)

## Python

Install from GitHub:

``` bash
pip install "git+https://github.com/ismayc/usbabynames#subdirectory=python"
```

Each table is a [polars](https://pola.rs) DataFrame, read on first use.

``` python
import polars as pl
from usbabynames import babynames

babynames.filter(pl.col("name") == "Chester", pl.col("year") >= 2020)
```

    #> shape: (6, 5)
    #> ┌──────┬─────┬─────────┬─────┬──────────┐
    #> │ year ┆ sex ┆ name    ┆ n   ┆ prop     │
    #> │ ---  ┆ --- ┆ ---     ┆ --- ┆ ---      │
    #> │ i64  ┆ str ┆ str     ┆ i64 ┆ f64      │
    #> ╞══════╪═════╪═════════╪═════╪══════════╡
    #> │ 2020 ┆ M   ┆ Chester ┆ 99  ┆ 0.000053 │
    #> │ 2021 ┆ M   ┆ Chester ┆ 68  ┆ 0.000036 │
    #> │ 2022 ┆ M   ┆ Chester ┆ 94  ┆ 0.00005  │
    #> │ 2023 ┆ M   ┆ Chester ┆ 96  ┆ 0.000052 │
    #> │ 2024 ┆ M   ┆ Chester ┆ 102 ┆ 0.000055 │
    #> │ 2025 ┆ M   ┆ Chester ┆ 107 ┆ 0.000058 │
    #> └──────┴─────┴─────────┴─────┴──────────┘

The two plots below use every year from 1880 to 2025, for boys. They
need a few more packages:
`pip install plotnine plotly kaleido pandas pyarrow`. Both start from
these tables:

``` python
panels = ["Boys named Chester", "Per 100,000 boys with a Social Security record"]
chester = (
    babynames.filter(name="Chester", sex="M")
    .select("year", pl.col("n").cast(pl.Float64).alias(panels[0]),
            (pl.col("prop") * 100_000).alias(panels[1]))
    .unpivot(index="year", variable_name="panel")
    .with_columns(pl.col("panel").cast(pl.Enum(panels)))
)

# Label the peak of each panel, and the last year
peak = pl.col("value").max().over("panel")
points = chester.with_columns(label_y=pl.col("value") + 0.05 * peak).filter(
    (pl.col("value") == peak) | (pl.col("year") == 2025)
)
points = points.with_columns(
    label=pl.Series(f"{r['year']}: {r['value']:,.0f}" for r in points.to_dicts())
)
points
```

    #> shape: (4, 5)
    #> ┌──────┬─────────────────────────────────┬─────────┬──────────┬─────────────┐
    #> │ year ┆ panel                           ┆ value   ┆ label_y  ┆ label       │
    #> │ ---  ┆ ---                             ┆ ---     ┆ ---      ┆ ---         │
    #> │ i64  ┆ enum                            ┆ f64     ┆ f64      ┆ str         │
    #> ╞══════╪═════════════════════════════════╪═════════╪══════════╪═════════════╡
    #> │ 1920 ┆ Boys named Chester              ┆ 3698.0  ┆ 3882.9   ┆ 1920: 3,698 │
    #> │ 2025 ┆ Boys named Chester              ┆ 107.0   ┆ 291.9    ┆ 2025: 107   │
    #> │ 1918 ┆ Per 100,000 boys with a Social… ┆ 352.072 ┆ 369.6756 ┆ 1918: 352   │
    #> │ 2025 ┆ Per 100,000 boys with a Social… ┆ 5.828   ┆ 23.4316  ┆ 2025: 6     │
    #> └──────┴─────────────────────────────────┴─────────┴──────────┴─────────────┘

### Plot with plotnine

``` python
import plotnine as p9

plot = (
    p9.ggplot(chester, p9.aes("year", "value"))
    + p9.geom_line(color="#1f5f8b", size=0.9)
    + p9.geom_point(data=points, color="#c8501e", size=2.4)
    + p9.geom_text(p9.aes(y="label_y", label="label"), va="bottom", size=11,
                   data=points.filter(pl.col("year") < 2025))
    + p9.geom_text(p9.aes(y="label_y", label="label"), va="bottom", size=11,
                   data=points.filter(year=2025), ha="right")
    + p9.facet_wrap("panel", ncol=1, scales="free_y")
    + p9.scale_x_continuous(breaks=range(1880, 2021, 20))
    + p9.scale_y_continuous(labels=lambda ys: [f"{y:,.0f}" for y in ys],
                            limits=(0, None), expand=(0.02, 0, 0.12, 0))
    + p9.labs(title="Chester peaked around 1920 and has edged up since 2021",
              x="Year of birth", y="",
              caption="Source: Social Security Administration. Early years cover only part of births.")
    + p9.theme_minimal(base_size=12)
    + p9.theme(figure_size=(8, 6.5), panel_grid_minor=p9.element_blank(),
               plot_title_position="plot",
               plot_title=p9.element_text(ha="left", margin={"b": 12, "units": "pt"}),
               strip_text=p9.element_text(ha="left", weight="bold"))
)

plot.save("python/figures/chester-plotnine.png", dpi=150, verbose=False)
```

![The same two line charts of boys named Chester, 1880 to 2025, drawn
with plotnine.](python/figures/chester-plotnine.png)

### Plot with plotly

``` python
import plotly.express as px

facets = dict(x="year", y="value", facet_col="panel", facet_col_wrap=1)
dots = px.scatter(
    points, **facets, text="label", color_discrete_sequence=["#c8501e"]
).update_traces(
    marker_size=9, textfont_color="black", cliponaxis=False, hoverinfo="skip",
    hovertemplate=None, textposition=["top center", "top left"],
)
fig = (
    px.line(chester, **facets, facet_row_spacing=0.13, height=650,
            template="plotly_white", color_discrete_sequence=["#1f5f8b"],
            labels={"year": "Year of birth", "value": ""},
            title="Chester peaked around 1920<br>and has edged up since 2021")
    .update_traces(line_simplify=False,
                   hovertemplate="%{x}: %{y:,.0f}<extra></extra>")
    .add_traces(dots.data)
    # Panel titles start at the left edge, so that they fit on a phone
    .for_each_annotation(lambda a: a.update(
        text=f"<b>{a.text.split('=')[1]}</b>", x=0, xanchor="left", xshift=-45))
    .update_xaxes(dtick=20, tick0=1880, range=[1876, 2029], tickangle=0,
                  showticklabels=True, ticklabelstandoff=8)
    .update_yaxes(matches=None, tickformat=",")
    .update_yaxes(range=[0, 4400], row=2)  # plotly counts rows from the bottom
    .update_yaxes(range=[0, 420], row=1)
    .update_layout(title_x=0, title_pad_l=10, margin=dict(l=55, r=20, t=100, b=60))
)

fig.write_image("python/figures/chester-plotly.png", width=800, height=650, scale=1.5)
```

![The same two line charts of boys named Chester, 1880 to 2025, drawn
with plotly.](python/figures/chester-plotly.png)

GitHub shows a still image. For the interactive chart, run `fig.show()`,
or save it as a page with `fig.write_html("chester-plotly.html")`.

## Differences from babynames 1.0.1

- SSA revises earlier years in each release. For 1880 to 2017, 116,866
  of the 1.9 million counts changed, by at most 181. In addition, 1,795
  rows are new and 384 are gone.
- `lifetables` has every birth year, not every tenth, and uses the 2026
  Trustees Report (intermediate assumptions). Its values differ from the
  original’s older projection.

## Limits

- A name with fewer than 5 uses for a sex in a year is not in the data.
- Social Security numbers began in 1936, so counts for early birth years
  cover only part of the births.

## Update the data

See [data-raw/README.md](data-raw/README.md).

## License

CC0, like the original. The data are US government publications.
