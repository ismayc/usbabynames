import pytest

import usbabynames as ub


def test_columns():
    assert list(ub.babynames) == ["year", "sex", "name", "n", "prop"]
    assert list(ub.applicants) == ["year", "sex", "n_all"]
    assert list(ub.births) == ["year", "births"]
    assert list(ub.lifetables) == "x qx lx dx Lx Tx ex sex year".split()


def test_years_and_rows():
    assert list(ub.babynames["year"].unique()) == list(range(1880, 2026))
    assert list(ub.births["year"]) == list(range(1909, 2026))
    assert len(ub.babynames) == 2_181_032
    assert len(ub.applicants) == 146 * 2
    assert len(ub.lifetables) == 126 * 2 * 120
    assert not ub.babynames.duplicated(["year", "sex", "name"]).any()


def test_known_values():
    b = ub.babynames
    top = b[(b["year"] == 2025) & (b["sex"] == "M")].head(3)
    assert list(top["name"]) == ["Liam", "Noah", "Oliver"]
    assert list(top["n"]) == [20818, 20358, 14939]
    assert ub.births["births"].iloc[-1] == 3_612_012
    assert ub.lifetables["ex"].iloc[0] == 51.51


def test_complete_and_sorted():
    b = ub.babynames
    assert not b.isna().any().any()
    assert b["n"].min() == 5
    assert (b.groupby(["year", "sex"])["n"].diff().dropna() <= 0).all()


def test_prop():
    m = ub.babynames.merge(ub.applicants, on=["year", "sex"])
    assert (m["prop"] - m["n"] / m["n_all"]).abs().max() < 1e-8


def test_tables_are_read_once_and_listed():
    assert ub.births is ub.births
    assert set(ub.__all__) <= set(dir(ub))


def test_unknown_table():
    with pytest.raises(AttributeError, match="nope"):
        ub.nope
