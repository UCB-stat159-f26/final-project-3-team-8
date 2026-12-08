"""Helpers for the calls for service analysis (Q1 and Q2)."""

import pandas as pd

MAIN_LEVELS = ("Level 0", "Level 1", "Level 2", "Level 3", "Level 4")


def priority_group(priority):
    """Keep priority levels 0 to 4 as coded and group the rest as "Other".

    Parameters
    ----------
    priority : pandas.Series of str
        The ``Priority`` column of the calls data.

    Returns
    -------
    pandas.Series of str
        ``"Level 0"`` to ``"Level 4"``, or ``"Other"`` for rare levels
        (5, 6, 9, and 1F) and for blank or missing values.
    """
    level = priority.str.strip()
    return level.where(level.isin(MAIN_LEVELS), "Other")


def priority_mix(groups, priority):
    """Count calls and compute the share of each priority level per group.

    Parameters
    ----------
    groups : pandas.Series
        The group of each call, such as its hour of day or ZIP code. Calls
        with a missing group are dropped.
    priority : pandas.Series of str
        The ``Priority`` column of the same calls.

    Returns
    -------
    pandas.DataFrame
        One row per group, with the number of ``calls`` and one column per
        priority level (``"Level 0"`` to ``"Level 4"`` and ``"Other"``)
        holding its share of the group's calls, from 0 to 1.
    """
    counts = pd.crosstab(groups, priority_group(priority))
    counts = counts.reindex(columns=[*MAIN_LEVELS, "Other"], fill_value=0)
    counts.columns.name = None
    calls = counts.sum(axis=1)
    mix = counts.div(calls, axis=0)
    mix.insert(0, "calls", calls)
    return mix


def is_mental_health(call_type, dispositions):
    """Flag calls that BPD recorded as mental-health related.

    Parameters
    ----------
    call_type : pandas.Series of str
        The ``Call_Type`` column of the calls data.
    dispositions : pandas.Series of str
        The ``Dispositions`` column, a comma-separated list of outcomes.

    Returns
    -------
    pandas.Series of bool
        True where the call type is ``"CFS 5150 - Mentally Ill"`` or the
        dispositions include ``"Mental Health"``. A missing value in one
        column does not hide a match in the other.
    """
    return (call_type == "CFS 5150 - Mentally Ill") | dispositions.str.contains(
        "Mental Health", regex=False, na=False
    )


def pair_months(monthly, start, end, years=2):
    """Pair each month with the same calendar month some years earlier.

    Parameters
    ----------
    monthly : pandas.Series
        One value per month, indexed by a monthly ``pandas.PeriodIndex``.
    start, end : str
        First and last month of the later period, such as ``"2023-10"``.
    years : int, optional
        How many years back to look for the earlier month. Defaults to 2.

    Returns
    -------
    pandas.DataFrame
        One row per later month, with columns ``before`` and ``after``.

    Raises
    ------
    KeyError
        If any month of either period is missing from ``monthly``.
    """
    after = pd.period_range(start, end, freq="M")
    return pd.DataFrame(
        {
            "before": monthly.loc[after - 12 * years].to_numpy(),
            "after": monthly.loc[after].to_numpy(),
        },
        index=after,
    )
