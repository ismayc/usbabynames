"""Builds the Python tables from data-raw/source/, independently of build.R.

Run from the repository root: python python/build_data.py
"""

import zipfile
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "data-raw" / "source"
OUT = ROOT / "python" / "src" / "usbabynames" / "data"
LAST_YEAR = 2025

wide = pd.read_csv(SRC / "ssa-applicants-2026.csv")
assert (wide["M"] + wide["F"] == wide["total"]).all()
applicants = (
    wide.melt("year", ["F", "M"], "sex", "n_all")
    .sort_values(["year", "sex"], ignore_index=True)
)

frames = []
with zipfile.ZipFile(SRC / "ssa-names-2026-05-08.zip") as z:
    for year in range(1880, LAST_YEAR + 1):
        with z.open(f"yob{year}.txt") as f:
            d = pd.read_csv(f, names=["name", "sex", "n"], keep_default_na=False)
        frames.append(d.assign(year=year))
# A stable sort keeps SSA's alphabetical order for ties on n.
babynames = (
    pd.concat(frames)
    .sort_values("n", ascending=False, kind="stable")
    .sort_values(["year", "sex"], kind="stable", ignore_index=True)
    .merge(applicants, on=["year", "sex"], how="left", validate="many_to_one")
)
babynames["prop"] = (babynames["n"] / babynames["n_all"]).round(8)
babynames = babynames[["year", "sex", "name", "n", "prop"]]

columns = "year x qx lx dx Lx Tx ex Dx Mx Ax Nx ax ax12".split()
lifetables = pd.concat(
    pd.read_csv(SRC / f"CohLifeTables_{s}_Alt2_TR2026.csv", skiprows=6, names=columns)
    .assign(sex=s)
    for s in ["M", "F"]
)
# Males come first, as in the R package.
lifetables = (
    lifetables[lifetables["year"] <= LAST_YEAR]
    .sort_values(["year", "sex", "x"], ascending=[True, False, True], ignore_index=True)
    [["x", "qx", "lx", "dx", "Lx", "Tx", "ex", "sex", "year"]]
)

births = pd.read_csv(SRC / "births.csv")

OUT.mkdir(parents=True, exist_ok=True)
for name in ["babynames", "applicants", "lifetables", "births"]:
    table = globals()[name]
    table.to_parquet(OUT / f"{name}.parquet", index=False, compression="zstd")
    print(f"{name}: {len(table):,} rows")
