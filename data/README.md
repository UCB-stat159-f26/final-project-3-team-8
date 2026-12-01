# Data codebook

All four files are snapshots from the [BPD Transparency Hub](https://bpd-transparency-initiative-berkeleypd.hub.arcgis.com/search), downloaded on **2026-12-01** with `make data` and stored gzipped. The Hub updates these datasets over time, so a fresh download may not match ours. To re-download a file, delete it and run `make data`.

Load the files only with `bpd.data.load(name)`. It reads the file and converts the UTC timestamps in `calls` and `cases` to Berkeley local time.

| File | Hub dataset (ArcGIS item id) | Rows x columns | Coverage in snapshot |
|---|---|---|---|
| `calls.csv.gz` | Calls for Service (`3be134af40954e19a3d308779a65f175`) | 351,184 x 12 | 2021-01-01 to 2026-09-25 |
| `cases.csv.gz` | Berkeley PD Cases 2016 to Current, the crime data (`4f77ec668f354c24aeabc101cfc23e35`) | 146,882 x 10 | 2016-01-01 to 2026-07-24 |
| `stops.csv.gz` | Berkeley PD Stop Data (2024 - Current) (`078f7d987228453ca30cf7a99311d8de`) | 10,931 x 58 | 2024-01-01 to 2026-05-26 |
| `collisions.csv.gz` | Collision Data (2011 to Current) (`fcb1720b81844fed9d2212ffe2f35c74`) | 16,639 x 19 | mostly 2011 to 2026-11-01 |

The Hub's CSV exports can end earlier than the live service. For example, the live calls service reached 2026-11-30 on the download date, but the export ends on 2026-09-25. Report results using the coverage in this table.

We do not use the Hub's Arrests Log. It holds only the last 30 days (181 rows on 2026-12-01) and has no location or call type.

## calls.csv.gz (Calls for Service)

One row per call. Columns: `Incident_Number`, `CreateDatetime`, `Call_Type`, `Source`, `Progress`, `Priority`, `Dispositions`, `Block_Address`, `City`, `ZIP_Code`, `NonBerkeley_Address`, `ObjectId`.

- `CreateDatetime` is when the call was created. It is stored in UTC (`2026/09/24 20:45:49+00`), and `load()` converts it to local time. 62 rows have no timestamp.
- There is **no dispatch time, arrival time, beat, or coordinates**. Location is only `Block_Address` and `ZIP_Code`.
- `Call_Type` has 137 values, such as `CFS 5150 - Mentally Ill` and `CFS 1042 - Welfare Check`.
- `Priority` values are `Level 0` to `Level 6`, `Level 9`, `Level 1F`, and a blank `Level ` value. The Hub does not say which level is most urgent.
- `Dispositions` is a comma-separated list of outcomes, such as `MDT Narrative Only`, `Mental Health`, `Homeless`, and `RIPA`. **The only arrest value is `Arrest only (no Case)`** (4,220 calls). Arrests that came with a case report are probably not flagged, so any arrest share from this column is a lower bound.

## cases.csv.gz (crime incidents)

One row per offense on a case. A case can have several rows, one per statute. Columns: `Case_Number`, `Occurred_Datetime`, `Incident_Type`, `Statute`, `Statute_Description`, `Statute_Type`, `Block_Address`, `City`, `ZIP_Code`, `ObjectId`.

- `Occurred_Datetime` is stored in UTC, and `load()` converts it to local time. 1 row has no timestamp.
- `Incident_Type` has 40 values, such as `Theft Misdemeanor (Under $950)` and `Burglary Auto`.
- 146,882 rows cover 107,305 distinct `Case_Number` values. Count distinct `Case_Number` values when you want incidents rather than offenses.

## stops.csv.gz (Stop Data, 2024 onward)

**One row per person stopped, not per stop.** There are 10,931 rows but only 10,650 unique `LEA_Record_ID` values, which is the number of stops. It has 58 columns, following the state RIPA stop-data format. The ones most likely to be used:

- `StopDate` (`MM/DD/YYYY`) and `StopTime` (`HH:MM`): local time
- `Latitude`, `Longitude`: WGS84 coordinates
- `TypeOfStopDesc`, `TrafficViolationType`, `ResultOfStop`
- The last column, `Unnamed: 57`, is empty. It comes from a trailing comma in the export.

## collisions.csv.gz (Collision Data)

One row per reported collision. Columns: `DateTime`, `Date`, `Time`, `Month`, `Year`, `Day of Week`, `Hour`, `Accident Location`, `PCF Description`, `PCF Category`, `Involved Objects`, `Party at Fault`, `Suspected Serious Injury`, `Suspected Minor Injury`, `Suspected Possible Injury`, `Injury Severity`, `ObjectId`, `x`, `y`.

- `DateTime` is in UTC, while `Date`, `Time`, `Hour`, and `Day of Week` (0 = Monday) are already in local time. Use the local columns.
- `x`, `y` are Web Mercator (EPSG:3857) in meters, not latitude and longitude.
- `Injury Severity` counts: No Injury 8,390; **Unspecified Injury 6,177** (almost all before 2023); Minor 1,218; Possible 582; Serious 232; Fatal 40.
- There is **no lighting-condition column**.
- `Involved Objects` is text such as `1 Car, 1 Pedestrian` or `1 Bicycle, 1 Car`. 3,699 rows match `Pedestrian` or `Bicycl`.
- 101 rows have no `Date`.
