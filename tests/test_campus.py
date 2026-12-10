import pandas as pd
import pytest

from bpd.campus import (
    count_daily_events,
    flag_arrest_dispositions,
    label_calendar_periods,
    summarize_arrest_share,
)


def test_flag_arrest_dispositions_matches_literal_text():
    dispositions = pd.Series(
        ["Arrest only (no Case)", "Primary Case, Arrest only (no Case), RIPA",
         "RIPA", "arrest", "", None],
        index=[10, 11, 12, 13, 14, 15],
    )
    expected = pd.Series([True, True, False, False, False, False], index=dispositions.index)
    pd.testing.assert_series_equal(flag_arrest_dispositions(dispositions), expected)


def test_summarize_arrest_share_retains_missing_dispositions_and_zip():
    calls = pd.DataFrame(
        {
            "Call_Type": ["Traffic", "Traffic", "Traffic", "Alarm", "Traffic"],
            "ZIP_Code": ["94704", "94704", "94704", "94704", None],
            "Dispositions": ["Arrest only (no Case)", None, "  ", "RIPA", ""],
        }
    )
    result = summarize_arrest_share(calls, ["Call_Type", "ZIP_Code"])
    traffic = result.loc[result["ZIP_Code"].eq("94704") & result["Call_Type"].eq("Traffic")].iloc[0]
    assert traffic["calls"] == 3
    assert traffic["recorded_arrests"] == 1
    assert traffic["missing_dispositions"] == 2
    assert traffic["recorded_arrest_share"] == pytest.approx(1 / 3)
    assert result.loc[result["Call_Type"].eq("Alarm"), "recorded_arrest_share"].item() == 0

    missing_zip = result.loc[result["ZIP_Code"].isna()].iloc[0]
    assert missing_zip["calls"] == 1
    assert missing_zip["missing_dispositions"] == 1
    assert result["calls"].sum() == len(calls)


def test_label_calendar_periods_inclusive_with_overrides_and_gap():
    dates = pd.date_range("2024-11-22", "2024-11-30")
    calendar = pd.DataFrame(
        [
            ("2024-11-22", "2024-11-28", "instruction"),
            ("2024-11-23", "2024-11-23", "big_game"),
            ("2024-11-28", "2024-11-28", "breaks"),
            ("2024-11-30", "2024-11-30", "finals"),
        ],
        columns=["start", "end", "period"],
    )
    labels = label_calendar_periods(dates, calendar)
    assert labels.fillna("uncovered").tolist() == [
        "instruction", "big_game", "instruction", "instruction", "instruction",
        "instruction", "breaks", "uncovered", "finals",
    ]


@pytest.mark.parametrize(
    "extra, message",
    [
        (("2024-11-22", "2024-11-23", "instruction"), "Overlapping instruction"),
        (("2024-11-23", "2024-11-24", "finals"), "Unexpected overlap"),
        (("2024-11-24", "2024-11-24", "big_game"), "single Saturday"),
        (("2024-11-30", "2024-11-30", "big_game"), "outside instruction"),
        (("2024-11-24", "2024-11-23", "breaks"), "Invalid calendar interval"),
    ],
)
def test_label_calendar_periods_rejects_invalid_intervals(extra, message):
    calendar = pd.DataFrame(
        [("2024-11-22", "2024-11-24", "instruction"), extra],
        columns=["start", "end", "period"],
    )
    with pytest.raises(ValueError, match=message):
        label_calendar_periods(pd.date_range("2024-11-22", "2024-11-30"), calendar)


def test_count_daily_events_deduplicates_and_keeps_zero_days():
    dates = pd.date_range("2024-11-22", periods=3, name="date")
    events = pd.DataFrame(
        {
            "event_id": [1, 1, 2, 3],
            "date": [dates[0], dates[0], dates[0], dates[1]],
            "area": ["ZIP 94704", "ZIP 94704", "ZIP 94704", "Rest of Berkeley"],
        }
    )
    counts = count_daily_events(events, dates)
    assert counts["ZIP 94704"].tolist() == [2, 0, 0]
    assert counts["Rest of Berkeley"].tolist() == [0, 1, 0]


@pytest.mark.parametrize("area", ["ZIP 94704", "Rest of Berkeley"])
def test_count_daily_events_rejects_conflicting_date_or_area(area):
    dates = pd.date_range("2024-11-22", periods=2, name="date")
    second_day = dates[1] if area == "ZIP 94704" else dates[0]
    events = pd.DataFrame(
        {"event_id": [1, 1], "date": [dates[0], second_day], "area": ["ZIP 94704", area]}
    )
    with pytest.raises(ValueError, match="conflicting dates or areas"):
        count_daily_events(events, dates)
