"""Helpers for the recorded arrest disposition analysis."""

import pandas as pd


def flag_arrest_dispositions(dispositions):
    """Flag calls whose disposition contains the literal text Arrest.

    Parameters
    ----------
    dispositions : pandas.Series of str
        Recorded dispositions, including comma-separated combinations.

    Returns
    -------
    pandas.Series of bool
        True for a case-sensitive match. Blank and missing values are False.
    """
    return dispositions.str.contains("Arrest", regex=False, na=False).astype(bool)


def summarize_arrest_share(calls, group_columns):
    """Count calls and recorded arrest flags for each observed group.

    Parameters
    ----------
    calls : pandas.DataFrame
        One row per call, with Dispositions and the grouping columns.
        The caller selects the geographic scope.
    group_columns : list of str
        Columns to group by. Missing group labels are retained for auditing.

    Returns
    -------
    pandas.DataFrame
        Group labels, total calls, recorded arrest calls, blank or missing
        dispositions, and the recorded arrest share as a proportion.
    """
    dispositions = calls["Dispositions"]
    counts = (
        calls[group_columns]
        .assign(
            recorded_arrests=flag_arrest_dispositions(dispositions),
            missing_dispositions=dispositions.fillna("").str.strip().eq(""),
        )
        .groupby(group_columns, dropna=False, observed=True)
        .agg(
            calls=("recorded_arrests", "size"),
            recorded_arrests=("recorded_arrests", "sum"),
            missing_dispositions=("missing_dispositions", "sum"),
        )
        .reset_index()
    )
    counts["recorded_arrest_share"] = counts["recorded_arrests"] / counts["calls"]
    return counts
