import pandas as pd
import pytest

from bpd.data import load


def write_calls(tmp_path, timestamps):
    pd.DataFrame({"CreateDatetime": timestamps, "Call_Type": "x"}).to_csv(
        tmp_path / "calls.csv.gz", index=False
    )


def test_load_converts_utc_to_berkeley_time(tmp_path):
    # Summer is UTC-7 (PDT), winter is UTC-8 (PST).
    write_calls(tmp_path, ["2026/07/01 19:00:00+00", "2026/01/01 20:00:00+00", None])
    df = load("calls", data_dir=tmp_path)
    ts = df["CreateDatetime"]
    assert str(ts.dt.tz) == "America/Los_Angeles"
    assert ts.iloc[0] == pd.Timestamp("2026-07-01 12:00", tz="America/Los_Angeles")
    assert ts.iloc[1] == pd.Timestamp("2026-01-01 12:00", tz="America/Los_Angeles")
    assert pd.isna(ts.iloc[2])


def test_load_rejects_unexpected_timestamp_format(tmp_path):
    write_calls(tmp_path, ["2026-07-01T19:00:00Z"])
    with pytest.raises(ValueError):
        load("calls", data_dir=tmp_path)


def test_load_rejects_unknown_dataset(tmp_path):
    with pytest.raises(ValueError):
        load("arrests", data_dir=tmp_path)
