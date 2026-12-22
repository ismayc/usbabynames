"""US baby names, 1880 to 2025, from the Social Security Administration.

Each table is a pandas DataFrame, read from disk on first use:
babynames, applicants, lifetables, and births.
"""

from importlib.resources import as_file, files

import pandas as pd

__version__ = "0.1.0"
__all__ = ["applicants", "babynames", "births", "lifetables"]


def __getattr__(name):
    if name not in __all__:
        raise AttributeError(f"module {__name__!r} has no attribute {name!r}")
    with as_file(files(__name__) / "data" / f"{name}.parquet") as path:
        table = pd.read_parquet(path)
    globals()[name] = table  # later uses skip this function
    return table


def __dir__():
    return sorted(set(globals()) | set(__all__))
