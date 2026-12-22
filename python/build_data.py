"""Builds the Python tables from data-raw/source/, independently of build.R.

Run from the repository root: python python/build_data.py
"""

import zipfile
from pathlib import Path

import polars as pl

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data-raw" / "source"
OUT = ROOT / "python" / "src" / "usbabynames" / "data"
LAST_YEAR = 2025

wide = pl.read_csv(SRC / "ssa-applicants-2026.csv")
assert (wide["M"] + wide["F"] == wide["total"]).all()
applicants = wide.unpivot(
    ["F", "M"], index="year", variable_name="sex", value_name="n_all"
).sort("year", "sex")

names_schema = {"name": pl.String, "sex": pl.String, "n": pl.Int64}
frames = []
with zipfile.ZipFile(SRC / "ssa-names-2026-05-08.zip") as z:
    for year in range(1880, LAST_YEAR + 1):
        d = pl.read_csv(
            z.read(f"yob{year}.txt"), has_header=False, schema=names_schema
        )
        frames.append(d.with_columns(year=pl.lit(year, pl.Int64)))
# maintain_order keeps SSA's alphabetical order for ties on n.
babynames = (
    pl.concat(frames)
    .sort("year", "sex", "n", descending=[False, False, True], maintain_order=True)
    .join(applicants, on=["year", "sex"], how="left", validate="m:1",
          maintain_order="left")
    .with_columns(prop=(pl.col("n") / pl.col("n_all")).round(8))
    .select("year", "sex", "name", "n", "prop")
)

life_schema = {"year": pl.Int64, "x": pl.Int64} | {
    c: pl.Float64 for c in "qx lx dx Lx Tx ex Dx Mx Ax Nx ax ax12".split()
}
# Males come first, as in the R package.
lifetables = (
    pl.concat(
        pl.read_csv(
            SRC / f"CohLifeTables_{s}_Alt2_TR2026.csv",
            skip_lines=6, has_header=False, schema=life_schema,
        ).with_columns(sex=pl.lit(s))
        for s in ["M", "F"]
    )
    .filter(pl.col("year") <= LAST_YEAR)
    .sort("year", "sex", "x", descending=[False, True, False])
    .select("x", "qx", "lx", "dx", "Lx", "Tx", "ex", "sex", "year")
)

births = pl.read_csv(SRC / "births.csv")

OUT.mkdir(parents=True, exist_ok=True)
for name in ["babynames", "applicants", "lifetables", "births"]:
    table = globals()[name]
    table.write_parquet(OUT / f"{name}.parquet", compression="zstd",
                        compression_level=19)
    print(f"{name}: {len(table):,} rows")
