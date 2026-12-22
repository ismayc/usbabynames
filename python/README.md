# usbabynames

US baby names from the Social Security Administration, 1880 to 2025, as polars
DataFrames. The tables match those in the R package of the same name.

```python
import polars as pl
from usbabynames import babynames, applicants, lifetables, births

babynames.filter(pl.col("name") == "Chester", pl.col("year") >= 2020)
```

`babynames` has one row for each year, sex, and name with at least 5 uses, with
the count `n` and the proportion `prop` of applicants of that sex and birth year.
`lifetables` has cohort life tables for birth years 1900 to 2025, and deaths
after 2023 in it are projections.
