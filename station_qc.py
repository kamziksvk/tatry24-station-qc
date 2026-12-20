# SPDX-License-Identifier: GPL-3.0-only
"""Clock checks and field-level screening for minute weather reports."""

from collections import Counter
from collections.abc import Mapping
from datetime import UTC, datetime
from zoneinfo import ZoneInfo


def civil(stamp, fold=None):
    """Only for explicitly civil operator input. Reject holes and unresolved folds."""
    zone = ZoneInfo("Europe/Bratislava")
    d = datetime.fromisoformat(stamp)
    if d.tzinfo is not None or fold not in (0, 1, None):
        raise ValueError("use a local wall time and fold 0, 1 or None")
    choices = set()
    for flag in (0, 1) if fold is None else (fold,):
        t = d.replace(tzinfo=zone, fold=flag).timestamp()
        if datetime.fromtimestamp(t, zone).replace(tzinfo=None) == d:
            choices.add(int(t))
    return choices.pop() if len(choices) == 1 else None


def to_utc(raw, offset):
    """Convert an ISO timestamp using a previously confirmed offset in hours."""
    if offset is None:
        return None
    d = datetime.fromisoformat(raw)
    if d.tzinfo is not None:
        return (
            int(d.timestamp())
            if d.utcoffset().total_seconds() == 3600 * offset
            else None
        )
    return int(d.replace(tzinfo=UTC).timestamp()) - 3600 * offset


def candidate(modified, raw):
    """Return a possible offset in hours, given two Unix timestamps."""
    lag = modified - raw
    offset = -round(lag / 3600)
    # Negative zone or a delay of a whole hour cannot be safely distinguished.
    if offset in (0, 1, 2) and 0 <= lag + 3600 * offset <= 900:
        return offset


def vote(modified, rows):
    """Estimate a shared offset from the latest timestamp per station in one batch."""
    latest = {}
    for r in rows:
        if not isinstance(r, Mapping):
            continue
        try:
            key = r["ind_kli"]
            if type(key) is not int and not (isinstance(key, str) and key.isdecimal()):
                continue
            k = int(key)
            raw = datetime.fromisoformat(r["minuta"])
            if raw.tzinfo is not None:
                continue
            stamp = int(raw.replace(tzinfo=UTC).timestamp())
            latest[k] = max(latest.get(k, stamp), stamp)
        except (ValueError, TypeError, KeyError, OverflowError, OSError):
            continue
    tally = Counter(candidate(modified, t) for t in latest.values())
    if not tally:
        return None
    best, n = tally.most_common(1)[0]
    return best if n >= 3 and n * 3 >= len(latest) * 2 else None


def confirm(state, modified, observed):
    """Mutate one feed’s state. Return a trusted offset or None to hold the batch."""
    if observed is not None and (
        type(observed) is not int or observed not in (0, 1, 2)
    ):
        raise ValueError("expected 0, 1, 2 or None")
    previous = state.get("last")
    if previous is not None and modified <= previous:
        return None
    count = 1
    if (
        previous is not None
        and observed == state.get("pending")
        and 180 <= modified - previous <= 420
    ):
        count = min(3, state.get("votes", 0) + 1)
    state.update(last=modified, pending=observed, votes=count)
    if observed is None:
        return None
    if observed != state.get("offset"):
        if count < 3:
            return None
        state["offset"] = observed
    return observed


def standard(z):
    """Estimate standard station pressure in hPa for an elevation in metres."""
    if type(z) not in (int, float) or not -500 <= z <= 9000:
        raise ValueError("elevation must be in metres between -500 and 9000")
    return 1013.25 * (1 - 2.25577e-5 * z) ** 5.25588


def surface(value, source, target):
    """Approximate the pressure at another elevation using a standard atmosphere."""
    return value * standard(target) / standard(source) if value is not None else None


def qc(row, z):
    """Screen six sensor fields at elevation z in metres. See README for order."""
    p = standard(z)
    vals = []
    bad = []
    for field, lo, hi in [
        ("t", -60, 50),
        ("vlh_rel", 0, 100),
        ("vie_vp_rych", 0, 100),
        ("tlak", p - 60, p + 60),
        ("zra_uhrn", 0, 50),
        ("vie_max_rych", 0, 125),
    ]:
        v = row.get(field)
        if v is not None and (type(v) not in (float, int) or not lo <= v <= hi):
            bad.append(field)
            v = None
        vals.append(v)
    return vals, bad
