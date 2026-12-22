#!/usr/bin/env bash
# Compares every value of the R and Python tables. Run from the package root,
# with a Python that has pandas and pyarrow: PYTHON=path/to/python
set -euo pipefail
tmp=$(mktemp -d)
trap 'rm -rf -- "$tmp"' EXIT
Rscript -e 'for (d in c("babynames", "applicants", "lifetables", "births")) {
  load(file.path("data", paste0(d, ".rda")))
  readr::write_csv(get(d), file.path(commandArgs(TRUE)[1], paste0(d, ".csv")))
}' "$tmp"
"${PYTHON:-python3}" - "$tmp" <<'PY'
import sys
import pandas as pd

for t in ["babynames", "applicants", "lifetables", "births"]:
    r = pd.read_csv(f"{sys.argv[1]}/{t}.csv", keep_default_na=False)
    p = pd.read_parquet(f"python/src/usbabynames/data/{t}.parquet")
    pd.testing.assert_frame_equal(r, p, check_dtype=False, rtol=0, atol=1e-12)
    print(f"{t}: {len(p):,} rows, all values equal")
PY
