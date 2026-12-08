import pandas as pd
import pytest

from bpd.calls import priority_group, priority_mix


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
