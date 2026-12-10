"""Helpers for the arrest disposition and academic calendar analyses."""

import pandas as pd

AREAS = ("ZIP 94704", "Rest of Berkeley")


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


def label_calendar_periods(dates, calendar):
    """Label local calendar days using inclusive academic calendar intervals.

    Parameters
    ----------
    dates : pandas.DatetimeIndex
        Timezone-naive midnights representing Berkeley-local dates.
    calendar : pandas.DataFrame
        Intervals with start, end, and period columns. Breaks and single
        Big Game Saturdays can override the base instruction interval.

    Returns
    -------
    pandas.Series of str
        Period per date, with missing labels for uncovered dates.

    Raises
    ------
    ValueError
        If a period or interval is invalid or overlaps are unexpected.
    """
    periods = ("instruction", "breaks", "finals", "big_game")
    days = {period: pd.DatetimeIndex([]) for period in periods}
    for start, end, period in calendar[["start", "end", "period"]].itertuples(index=False):
        start, end = pd.Timestamp(start), pd.Timestamp(end)
        if period not in periods or pd.isna(start) or pd.isna(end) or end < start:
            raise ValueError(f"Invalid calendar interval: {start}, {end}, {period}")
        if period == "big_game" and (start != end or start.day_of_week != 5):
            raise ValueError("Big Game must be a single Saturday")
        interval = pd.date_range(start, end)
        if not days[period].intersection(interval).empty:
            raise ValueError(f"Overlapping {period} intervals")
        days[period] = days[period].append(interval)

    if (
        not days["finals"].intersection(days["instruction"].union(days["breaks"])).empty
        or not days["big_game"].intersection(days["breaks"].union(days["finals"])).empty
        or not days["big_game"].difference(days["instruction"]).empty
    ):
        raise ValueError("Unexpected overlap or Big Game outside instruction")

    labels = pd.Series(pd.NA, index=dates, dtype="string", name="period")
    for period in periods:
        labels.loc[dates.isin(days[period])] = period
    return labels


def count_daily_events(events, dates):
    """Count distinct calls or cases on each covered date in both ZIP groups.

    Parameters
    ----------
    events : pandas.DataFrame
        Eligible records with complete event_id, date, and area columns.
        Dates are timezone-naive Berkeley-local midnights.
    dates : pandas.DatetimeIndex
        Covered dates to include, even when an area has no events.

    Returns
    -------
    pandas.DataFrame
        Counts indexed by date, with one column per area.

    Raises
    ------
    ValueError
        If an event ID has more than one date and area combination.
    """
    unique = events[["event_id", "date", "area"]].drop_duplicates()
    if unique["event_id"].duplicated().any():
        raise ValueError("An event ID has conflicting dates or areas")
    counts = unique.groupby(["date", "area"]).size().unstack(fill_value=0)
    return counts.reindex(index=dates, columns=AREAS, fill_value=0)
