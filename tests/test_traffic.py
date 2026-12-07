import numpy as np
import pandas as pd
import pytest

from bpd.traffic import grid_counts, in_bounds, is_severe, mercator_to_lonlat, road_user_type


def test_mercator_to_lonlat_known_points():
    # The origin maps to (0, 0); x = pi * R is the 180th meridian.
    lon, lat = mercator_to_lonlat([0.0, np.pi * 6378137.0], [0.0, 0.0])
    assert lon == pytest.approx([0.0, 180.0])
    assert lat == pytest.approx([0.0, 0.0])


def test_mercator_to_lonlat_berkeley_and_missing():
    # Web Mercator coordinates of about (-122.2727, 37.8716), downtown Berkeley.
    lon, lat = mercator_to_lonlat([-13611334.7, np.nan], [4561303.0, np.nan])
    assert lon[0] == pytest.approx(-122.2727, abs=1e-3)
    assert lat[0] == pytest.approx(37.8716, abs=1e-3)
    assert np.isnan(lon[1]) and np.isnan(lat[1])


def test_in_bounds_edges_and_missing():
    box = (0.0, 0.0, 1.0, 1.0)
    flags = in_bounds([0.5, 1.0, 1.5, np.nan], [0.5, 1.0, 0.5, 0.5], bounds=box)
    assert flags.tolist() == [True, True, False, False]


def test_grid_counts_assigns_points_to_cells():
    box = (0.0, 0.0, 2.0, 1.0)  # 2 columns x 1 row of 1-degree cells
    grid = grid_counts([0.1, 0.2, 1.5, 2.0, 5.0], [0.5, 0.5, 0.5, 1.0, 0.5], cell_deg=1.0, bounds=box)
    assert len(grid) == 2
    assert grid.sort_values("col")["count"].tolist() == [2, 2]  # (2, 1) lands in the last cell
    assert grid["lon"].sort_values().tolist() == [0.5, 1.5]
    assert grid["count"].sum() == 4  # the point at lon 5 is outside


def test_road_user_type():
    objects = pd.Series(["1 Car, 1 Pedestrian", "1 Bicycle, 1 Car", "1 Bicycle, 1 Pedestrian", "2 Car", None])
    assert road_user_type(objects).tolist() == ["Pedestrian", "Bicycle", "Pedestrian", None, None]


def test_is_severe():
    sev = pd.Series(["Fatal", "Serious Injury", "Minor Injury", "No Injury", None])
    assert is_severe(sev).tolist() == [True, True, False, False, False]
