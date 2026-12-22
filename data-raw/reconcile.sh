#!/usr/bin/env bash
# Compares every value of the R and Python tables. Run from the package root,
# with a Python that has polars: PYTHON=path/to/python
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
Rscript -e 'for (d in c("babynames", "applicants", "lifetables", "births")) {
  load(file.path("data", paste0(d, ".rda")))
  readr::write_csv(get(d), file.path(commandArgs(TRUE)[1], paste0(d, ".csv")))
}' "$tmp"
"${PYTHON:-python3}" - "$tmp" <<'PY'
import sys
import polars as pl
from polars.testing import assert_frame_equal

for t in ["babynames", "applicants", "lifetables", "births"]:
    p = pl.read_parquet(f"python/src/usbabynames/data/{t}.parquet")
    r = pl.read_csv(f"{sys.argv[1]}/{t}.csv", schema=p.schema)
    assert_frame_equal(r, p, rel_tol=0, abs_tol=1e-12)
    print(f"{t}: {len(p):,} rows, all values equal")
PY
