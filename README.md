# usbabynames

US baby names from the Social Security Administration (SSA), 1880 to 2025, for
R and Python. It is an updated version of Hadley Wickham's
[babynames](https://github.com/hadley/babynames) package, whose data end in
2017. The tables and columns keep their names, so old code needs only a new
`library()` line.

| Table | Rows | Contents |
|---|---|---|
| `babynames` | 2,181,032 | `year`, `sex`, `name`, `n`, and `prop`, for names with at least 5 uses, 1880 to 2025 |
| `applicants` | 292 | Applicants for a Social Security card by birth year and sex, 1880 to 2025 |
| `lifetables` | 30,240 | SSA cohort life tables for each birth year, 1900 to 2025 |
| `births` | 117 | Live births, 1909 to 2025 |

## R

```r
# from the package folder
install.packages("remotes")
remotes::install_local(".")

library(usbabynames)
subset(babynames, name == "Chester" & year >= 2020)
```

![Two line charts of boys named Chester by birth year, 1880 to 2025. The count peaks at 3,698 in 1920 and is 107 in 2025. The share peaks at 352 per 100,000 boys in 1918 and is 6 in 2025.](man/figures/README-chester.png)

The script for this plot is [data-raw/readme-plot.R](data-raw/readme-plot.R).

If the original babynames package is attached too, the one attached last wins.
Write `usbabynames::babynames` to be certain.

## Python

```bash
pip install ./python
```

```python
import polars as pl
from usbabynames import babynames

babynames.filter(pl.col("name") == "Chester", pl.col("year") >= 2020)
```

Each table is a [polars](https://pola.rs) DataFrame, read on first use.

The same plot with [plotnine](https://plotnine.org):

![Drawn with plotnine. Two line charts of boys named Chester by birth year, 1880 to 2025, with the same values as the R plot above.](python/figures/chester-plotnine.png)

And with [plotly](https://plotly.com/python/), as a still image here:

![Drawn with plotly. Two line charts of boys named Chester by birth year, 1880 to 2025, with the same values as the R plot above.](python/figures/chester-plotly.png)

The script for both is [python/readme_plots.py](python/readme_plots.py). Give it a
folder to get the interactive plotly page too:

```bash
pip install --group python/pyproject.toml:plots
python python/readme_plots.py .
```

## Differences from babynames 1.0.1

* SSA revises earlier years in each release. For 1880 to 2017, 116,866 of the
  1.9 million counts changed, by at most 181. In addition, 1,795 rows are new
  and 384 are gone.
* `lifetables` has every birth year, not every tenth, and uses the 2026
  Trustees Report (intermediate assumptions). Its values differ from the
  original's older projection.

## Limits

* A name with fewer than 5 uses for a sex in a year is not in the data.
* Social Security numbers began in 1936, so counts for early birth years cover
  only part of the births.

## Update the data

See [data-raw/README.md](data-raw/README.md).

## License

CC0, like the original. The data are US government publications.
