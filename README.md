# Tatry24 Station QC

[![Tests](https://github.com/kamziksvk/tatry24-station-qc/actions/workflows/tests.yml/badge.svg)](https://github.com/kamziksvk/tatry24-station-qc/actions/workflows/tests.yml) · [Slovensky](README.sk.md) · [Releases](https://github.com/kamziksvk/tatry24-station-qc/releases) · [GPL-3.0-only](LICENSE)

**Offline quality checks for mountain weather stations** · Python 3.11+ · Tatry24 Open Weather Initiative

A weather station at 2,635 metres reports 718 hPa, −12 °C and 101% humidity. Which readings should a dashboard keep? This Python module checks pressure against station elevation and screens each measurement separately. In this example it keeps the pressure and temperature and flags humidity.

The checks come from work on [Tatry24 weather in Tatranská Lomnica, Slovakia](https://pocasie.tatry24.sk/). This standalone version lets other developers reproduce two specific problems in mountain weather feeds using synthetic observations. It runs offline and includes no station datasets, API credentials or deployment configuration.

## Quick start

Download a [source release](https://github.com/kamziksvk/tatry24-station-qc/releases), unpack it and run `python -m pip install .` in a virtual environment. For a minimal installation you can also copy `station_qc.py` and the licence into your project. The local time helper requires IANA time zone data.

From the directory containing `station_qc.py`, run the following in a Python interpreter.

```python
from station_qc import qc, civil

values, rejected = qc({"t": -12, "vlh_rel": 101, "tlak": 718}, z=2635)
assert values == [-12, None, None, 718, None, None]
assert rejected == ["vlh_rel"]

# This time occurred twice in Bratislava when daylight saving ended.
assert civil("2026-10-25T02:30") is None
assert civil("2026-10-25T02:30", fold=1) - civil("2026-10-25T02:30", fold=0) == 3600
```

Windows installations include a dependency on `tzdata`. On other platforms install it if the system has no time zone database. To run the tests and [clock example](examples/clock.py) from a source checkout, use the following commands.

```sh
python -m pip install -e ".[test]"
python -m pytest -q
python examples/clock.py
```

## How to adapt a feed

`qc(row, z)` takes elevation in metres and returns a list of values in the order below and a list of rejected field names. Missing fields are returned as `None` and are excluded from the rejection list. Supply numeric values and adapt thresholds to your units and reporting period.

| Input key | Measurement | Inclusive range |
| --- | --- | --- |
| t | Temperature in °C | −60 to 50 |
| vlh_rel | Relative humidity in % | 0 to 100 |
| vie_vp_rych | Wind speed in m/s | 0 to 100 |
| tlak | Station pressure in hPa | Standard pressure at elevation ±60 |
| zra_uhrn | Rainfall in mm per minute | 0 to 50 |
| vie_max_rych | Gust speed in m/s | 0 to 125 |

The elevation must be between −500 and 9,000 metres. Use station pressure before sea-level correction. These bounds are screening heuristics. A value within the limits can still be erroneous.

## Checking the feed clock

Use `civil` for local time entered by an operator in Europe/Bratislava. A missing spring hour returns `None`. In the repeated autumn hour, use `fold=0` for the first occurrence and `fold=1` for the second. For a feed with an undocumented shared timestamp convention, use the following separate workflow.

1. Pass a trusted batch modification time in Unix seconds and rows with station ID `ind_kli` and naive ISO time `minuta` to `vote(modified, rows)`. Use integer IDs or decimal strings. Rows with explicit offsets are excluded from voting. Only the latest valid timestamp from each distinct station counts.
2. Keep a separate dictionary per feed. Call `confirm(state, modified, vote_result)` for every batch. Hold the batch when the result is `None`. Zero is a valid UTC offset.
3. Convert a valid ISO measurement time with `to_utc(raw, offset)`. Check individual readings for age separately before displaying them.

The estimator considers UTC, UTC+1 and UTC+2 with a delay of 0–15 minutes. A vote needs at least three stations and a two-thirds majority. Starting or switching offsets requires three matching batches spaced 180–420 seconds apart. A delay of a whole hour can mimic a clock change. Prefer an explicit, reliable offset when available.

### Example of a clock change

The [worked example](examples/clock.py) starts with a previously confirmed UTC+1 feed. Four stations switch to UTC. The first two batches are held while the new convention is checked.

| Batch published (UTC) | Station clock | Result |
| --- | --- | --- |
| 01:05 | 01:01 | Hold |
| 01:10 | 01:06 | Hold |
| 01:15 | 01:11 | Accept 01:11 UTC |

## Project and maintenance

This is the first standalone release of the station checks developed for Tatry24. The weather portal illustrates the original use case. This repository distributes the checks and synthetic examples only. It does not redistribute provider data, issue forecasts or certify observations for safety decisions.

Primary maintainer [@kamziksvk](https://github.com/kamziksvk) oversees changes, tests and releases. Reproducible cases from other elevations and reporting intervals are welcome. See the [contribution guide](CONTRIBUTING.md) and [security policy](SECURITY.md).

## License

GNU General Public License version 3 only. See [LICENSE](LICENSE).
