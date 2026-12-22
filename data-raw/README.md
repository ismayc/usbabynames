# Data sources and yearly update

Downloaded December 22, 2026.

| File in `source/` | Origin |
|---|---|
| `ssa-names-2026-05-08.zip` | [names.zip](https://www.ssa.gov/oact/babynames/names.zip), dated May 8, 2026 |
| `ssa-applicants-2026.csv` | Table on [numberUSbirths.html](https://www.ssa.gov/oact/babynames/numberUSbirths.html) |
| `CohLifeTables_M_Alt2_TR2026.csv`, `CohLifeTables_F_Alt2_TR2026.csv` | [2026 Trustees Report files](https://www.ssa.gov/OACT/Downloadables/CY/index.html), Alternative II |
| `births.csv` | 1909 to 2009 from babynames 1.0.1; 2010 to 2024 from [NVSR 75-2](https://www.cdc.gov/nchs/data/nvsr/nvsr75/nvsr75-02.pdf), Table 1; 2025 from [NCHS Data Brief 571](https://www.cdc.gov/nchs/products/databriefs/db571.htm) |

## Update

SSA releases a new year each May.

1. Download the new files in a browser. ssa.gov answered `curl` with a 403.
2. Add the new birth count to `births.csv`.
3. Change the file names and `last_year` in `build.R` and `python/build_data.py`.
4. Run `Rscript data-raw/build.R` and `python python/build_data.py`.
5. Change the years and expected values in both test files, `DESCRIPTION`,
   `R/data.R`, `README.qmd`, and `python/README.md`. Then run `Rscript -e 'devtools::document()'`.
6. Install both packages, then build `README.md` and its plots (see below).
   Correct the plot titles and alt text in `README.qmd` if the numbers changed.
7. Run `Rscript -e 'devtools::check()'`, `pytest python`, and
   `data-raw/reconcile.sh`.

## Build README.md

`README.md` is made from `README.qmd`, which runs the R and Python examples and
draws the plots. Never edit `README.md` directly. This needs Quarto, Chrome (for
the plotly image), and the R packages knitr, rmarkdown, reticulate, and ggplot2.

```bash
python3 -m venv .venv
.venv/bin/pip install -e ./python
.venv/bin/pip install --group python/pyproject.toml:plots
RETICULATE_PYTHON="$PWD/.venv/bin/python" quarto render README.qmd
```
