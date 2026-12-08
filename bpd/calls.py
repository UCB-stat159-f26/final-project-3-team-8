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
