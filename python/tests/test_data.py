import polars as pl
import pytest

import usbabynames as ub


def test_tables_are_polars_with_expected_columns():
    assert all(isinstance(getattr(ub, t), pl.DataFrame) for t in ub.__all__)
    assert ub.babynames.schema == {
        "year": pl.Int64, "sex": pl.String, "name": pl.String,
        "n": pl.Int64, "prop": pl.Float64,
    }
    assert ub.applicants.columns == ["year", "sex", "n_all"]
    assert ub.births.columns == ["year", "births"]
    assert ub.lifetables.columns == "x qx lx dx Lx Tx ex sex year".split()


def test_years_and_rows():
    years = ub.babynames["year"].unique(maintain_order=True)
    assert years.to_list() == list(range(1880, 2026))
    assert ub.births["year"].to_list() == list(range(1909, 2026))
    assert len(ub.babynames) == 2_181_032
    assert len(ub.applicants) == 146 * 2
    assert len(ub.lifetables) == 126 * 2 * 120
    assert ub.babynames.n_unique(["year", "sex", "name"]) == len(ub.babynames)


def test_known_values():
    top = ub.babynames.filter(year=2025, sex="M").head(3)
    assert top["name"].to_list() == ["Liam", "Noah", "Oliver"]
    assert top["n"].to_list() == [20818, 20358, 14939]
    assert ub.births["births"][-1] == 3_612_012
    assert ub.lifetables["ex"][0] == 51.51


def test_complete_and_sorted():
    b = ub.babynames
    assert sum(b.null_count().row(0)) == 0
    assert b["n"].min() == 5
    steps = b.select(pl.col("n").diff().over("year", "sex"))["n"]
    assert steps.max() <= 0


def test_prop():
    m = ub.babynames.join(ub.applicants, on=["year", "sex"])
    assert len(m) == len(ub.babynames)
    assert (m["prop"] - m["n"] / m["n_all"]).abs().max() < 1e-8


def test_tables_are_read_once_and_listed():
    assert ub.births is ub.births
    assert set(ub.__all__) <= set(dir(ub))


def test_unknown_table():
    with pytest.raises(AttributeError, match="nope"):
        ub.nope
