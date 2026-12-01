"""Load the BPD Transparency Hub snapshots committed in ``data/``."""

from pathlib import Path

import pandas as pd

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
DATASETS = ("calls", "cases", "stops", "collisions")
LOCAL_TZ = "America/Los_Angeles"

# Timestamp columns the Hub stores in UTC, written like "2026/09/24 20:45:49+00".
UTC_COLUMNS = {"calls": "CreateDatetime", "cases": "Occurred_Datetime"}


def load(name, data_dir=DATA_DIR):
    """Load one dataset snapshot as a DataFrame.

    Parameters
    ----------
    name : str
        Dataset name: one of ``"calls"``, ``"cases"``, ``"stops"``, or
        ``"collisions"``. The file read is ``<data_dir>/<name>.csv.gz``.
    data_dir : str or pathlib.Path, optional
        Folder that holds the snapshots. Defaults to the repo's ``data/``.

    Returns
    -------
    pandas.DataFrame
        One row per record, with the columns as published. For ``"calls"``
        and ``"cases"`` the timestamp column (``CreateDatetime`` or
        ``Occurred_Datetime``) is converted from UTC to Berkeley local time
        (America/Los_Angeles). Missing timestamps become ``NaT``.

    Raises
    ------
    ValueError
        If ``name`` is not one of the four datasets, or a timestamp is not
        in the expected UTC format.
    """
    if name not in DATASETS:
        raise ValueError(f"unknown dataset {name!r}; expected one of {DATASETS}")
    df = pd.read_csv(Path(data_dir) / f"{name}.csv.gz", encoding="utf-8-sig", low_memory=False)
    col = UTC_COLUMNS.get(name)
    if col is not None:
        utc = pd.to_datetime(df[col].str.removesuffix("+00"), format="%Y/%m/%d %H:%M:%S")
        df[col] = utc.dt.tz_localize("UTC").dt.tz_convert(LOCAL_TZ)
    return df
