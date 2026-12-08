import pandas as pd
import pytest

from bpd.calls import is_mental_health, pair_months, priority_group, priority_mix


def test_priority_group_keeps_main_levels_and_groups_the_rest():
    raw = pd.Series(["Level 0", "Level 4", "Level 9", "Level 1F", "Level ", None])
    assert priority_group(raw).tolist() == [
        "Level 0", "Level 4", "Other", "Other", "Other", "Other",
    ]


def test_priority_mix_counts_and_shares():
    zips = pd.Series([94704, 94704, 94704, 94704, 94710, None])
    priority = pd.Series(["Level 2", "Level 2", "Level 4", "Level ", "Level 1", "Level 1"])
    mix = priority_mix(zips, priority)

    assert mix["calls"].to_dict() == {94704: 4, 94710: 1}
    assert mix.loc[94704, "Level 2"] == pytest.approx(0.5)
    assert mix.loc[94704, "Level 4"] == pytest.approx(0.25)
    assert mix.loc[94704, "Other"] == pytest.approx(0.25)
    assert mix.loc[94710, "Level 3"] == 0
    assert mix.drop(columns="calls").sum(axis=1).tolist() == pytest.approx([1, 1])


def test_is_mental_health_matches_either_column():
    call_type = pd.Series(
        ["CFS 5150 - Mentally Ill", "CFS 415 - Disturbance", "CFS 5150 - Mentally Ill", "CFS 484 - Theft"]
    )
    dispositions = pd.Series(["RIPA", "Homeless, Mental Health", None, None])
    assert is_mental_health(call_type, dispositions).tolist() == [True, True, True, False]


def test_pair_months_uses_the_same_calendar_month():
    months = pd.period_range("2021-01", "2023-12", freq="M")
    monthly = pd.Series(range(36), index=months)
    pairs = pair_months(monthly, "2023-11", "2023-12")
    assert pairs["before"].tolist() == [10, 11]  # Nov and Dec 2021
    assert pairs["after"].tolist() == [34, 35]  # Nov and Dec 2023


def test_pair_months_rejects_missing_months():
    monthly = pd.Series([1, 2], index=pd.period_range("2023-01", "2023-02", freq="M"))
    with pytest.raises(KeyError):
        pair_months(monthly, "2023-01", "2023-02")
