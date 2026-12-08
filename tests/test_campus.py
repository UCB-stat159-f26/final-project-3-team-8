import pandas as pd
import pytest

from bpd.campus import flag_arrest_dispositions, summarize_arrest_share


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
