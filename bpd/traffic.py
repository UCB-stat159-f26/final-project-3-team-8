"""Helpers for the stops and collisions analysis (Q3 and Q4)."""

import numpy as np
import pandas as pd

EARTH_RADIUS = 6378137.0  # meters, the sphere used by Web Mercator (EPSG:3857)

# Rough bounding box around the City of Berkeley, in longitude and latitude.
BERKELEY_BOUNDS = (-122.325, 37.845, -122.230, 37.910)

SEVERE_LEVELS = ("Serious Injury", "Fatal")


def mercator_to_lonlat(x, y):
    """Convert Web Mercator (EPSG:3857) coordinates to longitude and latitude.

    Parameters
    ----------
    x : array-like of float
        Easting in meters, such as the ``x`` column of the collisions data.
    y : array-like of float
        Northing in meters, such as the ``y`` column of the collisions data.

    Returns
    -------
    tuple of numpy.ndarray
        ``(lon, lat)`` in decimal degrees (WGS84). Missing inputs stay NaN.
    """
    x = np.asarray(x, dtype=float)
    y = np.asarray(y, dtype=float)
    lon = np.degrees(x / EARTH_RADIUS)
    lat = np.degrees(2 * np.arctan(np.exp(y / EARTH_RADIUS)) - np.pi / 2)
    return lon, lat


def in_bounds(lon, lat, bounds=BERKELEY_BOUNDS):
    """Flag points that fall inside a longitude/latitude box.

    Parameters
    ----------
    lon : array-like of float
        Longitudes in decimal degrees.
    lat : array-like of float
        Latitudes in decimal degrees.
    bounds : tuple of float, optional
        ``(lon_min, lat_min, lon_max, lat_max)``. Defaults to a box around
        Berkeley.

    Returns
    -------
    numpy.ndarray of bool
        True where the point is inside the box (edges included). Missing
        coordinates give False.
    """
    lon = np.asarray(lon, dtype=float)
    lat = np.asarray(lat, dtype=float)
    lon_min, lat_min, lon_max, lat_max = bounds
    return (lon >= lon_min) & (lon <= lon_max) & (lat >= lat_min) & (lat <= lat_max)


def grid_counts(lon, lat, cell_deg=0.005, bounds=BERKELEY_BOUNDS):
    """Count points in each cell of a regular longitude/latitude grid.

    Parameters
    ----------
    lon : array-like of float
        Longitudes in decimal degrees.
    lat : array-like of float
        Latitudes in decimal degrees.
    cell_deg : float, optional
        Cell width and height in degrees. The default 0.005 is about
        440 m east-west and 555 m north-south at Berkeley's latitude.
    bounds : tuple of float, optional
        ``(lon_min, lat_min, lon_max, lat_max)`` of the grid. Points outside
        it are dropped.

    Returns
    -------
    pandas.DataFrame
        One row per grid cell (every cell, including empty ones), with
        columns ``col`` and ``row`` (int cell indices from the south-west
        corner), ``lon`` and ``lat`` (float cell centre), and ``count`` (int).
    """
    lon = np.asarray(lon, dtype=float)
    lat = np.asarray(lat, dtype=float)
    lon_min, lat_min, lon_max, lat_max = bounds
    n_cols = int(np.ceil(round((lon_max - lon_min) / cell_deg, 9)))
    n_rows = int(np.ceil(round((lat_max - lat_min) / cell_deg, 9)))

    keep = in_bounds(lon, lat, bounds)
    cols = np.minimum(((lon[keep] - lon_min) // cell_deg).astype(int), n_cols - 1)
    rows = np.minimum(((lat[keep] - lat_min) // cell_deg).astype(int), n_rows - 1)
    counts = np.zeros((n_rows, n_cols), dtype=int)
    np.add.at(counts, (rows, cols), 1)

    rr, cc = np.meshgrid(np.arange(n_rows), np.arange(n_cols), indexing="ij")
    return pd.DataFrame({
        "col": cc.ravel(),
        "row": rr.ravel(),
        "lon": lon_min + (cc.ravel() + 0.5) * cell_deg,
        "lat": lat_min + (rr.ravel() + 0.5) * cell_deg,
        "count": counts.ravel(),
    })


def road_user_type(involved_objects):
    """Classify collisions by the vulnerable road user involved.

    Parameters
    ----------
    involved_objects : pandas.Series of str
        The ``Involved Objects`` column of the collisions data, for example
        ``"1 Car, 1 Pedestrian"`` or ``"1 Bicycle, 1 Car"``.

    Returns
    -------
    pandas.Series of str
        ``"Pedestrian"`` if a pedestrian is involved, otherwise ``"Bicycle"``
        if a bicycle is involved, otherwise ``None``. A collision with both
        counts as ``"Pedestrian"``. Missing values give ``None``.
    """
    text = involved_objects.fillna("")
    labels = np.select(
        [text.str.contains("Pedestrian", case=False), text.str.contains("Bicycl", case=False)],
        ["Pedestrian", "Bicycle"],
        default=None,
    )
    return pd.Series(labels, index=involved_objects.index, dtype=object)


def is_severe(injury_severity):
    """Flag collisions with a serious or fatal injury.

    Parameters
    ----------
    injury_severity : pandas.Series of str
        The ``Injury Severity`` column of the collisions data.

    Returns
    -------
    pandas.Series of bool
        True where the value is ``"Serious Injury"`` or ``"Fatal"``.
    """
    return injury_severity.isin(SEVERE_LEVELS)
