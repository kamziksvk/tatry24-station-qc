# SPDX-License-Identifier: GPL-3.0-only
from datetime import UTC, datetime, timedelta

import pytest

import station_qc as clock


def epoch(v):
    return int(datetime.fromisoformat(v).replace(tzinfo=UTC).timestamp())


def packet(stamp, hours=0, lag=6, n=5):
    raw = datetime.fromtimestamp(stamp, UTC).replace(tzinfo=None) + timedelta(
        hours=hours, minutes=-lag
    )
    return [{"ind_kli": 100 + i, "minuta": raw.isoformat()} for i in range(n)]


def test_not_fixed_cet():
    d = epoch("2026-12-11T23:15")
    assert clock.vote(d, packet(d)) == 0
    assert clock.vote(d, packet(d, 1)) == 1
    assert clock.vote(d, packet(d, -1)) is None
    assert clock.vote(d, packet(d, n=2)) is None
    assert clock.vote(d, packet(d, lag=40)) is None
    assert clock.vote(d, packet(d, lag=-1)) is None
    assert (
        clock.vote(
            d,
            packet(d, 1, n=3)
            + [dict(r, ind_kli=r["ind_kli"] + 10) for r in packet(d, n=3)],
        )
        is None
    )


def test_consecutive_votes_quarantine_and_replay():
    state = {"offset": 1}
    t = epoch("2026-10-25T01:05")
    assert clock.confirm(state, t, 0) is None
    assert clock.confirm(state, t, 0) is None
    assert clock.confirm(state, t + 300, 0) is None
    assert clock.confirm(state, t + 600, 0) == 0
    assert clock.confirm(state, t + 900, None) is None
    assert clock.confirm(state, t + 1200, 0) == 0
    assert clock.confirm(state, t + 1500, 1) is None
    assert clock.confirm(state, t + 2700, 1) is None
    assert state["offset"] == 0


def test_transitions():
    for v, z in [
        ("2026-03-29T00:59", 0),
        ("2026-03-29T01:00", 1),
        ("2027-03-28T01:00", 1),
        ("2026-10-25T00:30", 1),
        ("2026-10-25T01:30", 0),
        ("2026-12-11T23:59", 0),
    ]:
        t = epoch(v)
        raw = packet(t + 360, z)[0]["minuta"]
        assert clock.to_utc(raw, z) == t
    assert clock.to_utc("2026-10-25T01:30", None) is None
    assert clock.civil("2026-03-29T02:30") is None
    assert clock.civil("2026-10-25T02:30") is None
    assert clock.civil("2026-10-25T02:30", 0) == epoch("2026-10-25T00:30")
    assert clock.civil("2026-10-25T02:30", 1) == epoch("2026-10-25T01:30")


def test_qc_isolation_and_pressure():
    r = {"t": -12, "tlak": 718, "vlh_rel": 101, "vie_vp_rych": 52, "zra_uhrn": -1}
    vals, bad = clock.qc(r, 2635)
    assert vals[:4] == [-12, None, 52, 718] and len(bad) == 2
    assert clock.qc(dict(r, tlak=1014), 2635)[0][3] is None
    assert clock.qc(dict(r, tlak=845), 1323)[0][3] == 845
    assert 901 < clock.surface(900, 845, 827) < 904
    assert clock.surface(None, 845, 827) is None


def test_duplicate_station_cannot_form_quorum():
    t = epoch("2026-12-19T15:00")
    assert clock.vote(t, packet(t, n=1) * 10) is None


def test_missing_invalid_and_nonfinite_fields():
    vals, bad = clock.qc(
        {"t": float("nan"), "vlh_rel": False, "vie_vp_rych": 0, "zra_uhrn": 0}, 800
    )
    assert vals == [None, None, 0, None, 0, None]
    assert bad == ["t", "vlh_rel"]


def test_freshness_boundary():
    t = epoch("2026-12-19T15:00")
    assert clock.candidate(t, t - 900) == 0
    assert clock.candidate(t, t - 901) is None


def test_explicit_offset_must_agree():
    stamp = "2026-08-01T14:00:00+02:00"
    assert clock.to_utc(stamp, 2) == epoch("2026-08-01T12:00")
    assert clock.to_utc(stamp, 1) is None


def test_mixed_reports_and_bad_rows():
    t = epoch("2026-12-19T15:00")
    rows = packet(t, hours=1, n=4) + packet(t, n=2)
    rows.extend([{}, {"ind_kli": 20, "minuta": "invalid"}, None])
    assert clock.vote(t, rows) == 1


def test_startup_needs_three_batches():
    state = {}
    t = epoch("2026-12-19T15:00")
    assert [clock.confirm(state, t + i * 300, 2) for i in range(3)] == [None, None, 2]


@pytest.mark.parametrize("height", [True, float("nan"), -501, 9001, None])
def test_bad_elevation_fails_closed(height):
    with pytest.raises(ValueError):
        clock.qc({"tlak": 800}, height)


def test_aware_times_are_excluded_from_naive_vote():
    t = epoch("2026-10-25T01:05")
    rows = packet(t)
    for row in rows:
        row["minuta"] += "Z"
    assert clock.vote(t, rows) is None
    with pytest.raises(ValueError):
        clock.civil("2026-10-25T01:05Z")


def test_bad_ids_cannot_inflate_vote_count():
    t = epoch("2026-10-25T01:05")
    rows = packet(t, n=2)
    for key in ("0100", 8.3, False, float("inf"), None):
        rows.append(dict(rows[0], ind_kli=key))
    assert clock.vote(t, rows) is None


def test_bad_vote_does_not_change_state():
    state = {"offset": 1}
    with pytest.raises(ValueError):
        clock.confirm(state, 300, 3)
    assert state == {"offset": 1}


def test_clock_example(capsys):
    import runpy
    from pathlib import Path

    runpy.run_path(str(Path(__file__).parent / "examples" / "clock.py"))
    lines = capsys.readouterr().out.splitlines()
    assert [line.endswith("hold batch") for line in lines] == [True, True, False]
    assert lines[-1].endswith("accepted 2026-10-25T01:11:00+00:00")


def test_zero_and_upper_limits():
    values, bad = clock.qc(
        {
            "t": -60,
            "vlh_rel": 100,
            "vie_vp_rych": 0,
            "zra_uhrn": 50,
            "vie_max_rych": 125,
        },
        0,
    )
    assert values == [-60, 100, 0, None, 50, 125]
    assert not bad
