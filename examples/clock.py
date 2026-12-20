# SPDX-License-Identifier: GPL-3.0-only
"""Walk through a feed switching from UTC+1 to UTC with synthetic rows."""

from datetime import UTC, datetime, timedelta

from station_qc import confirm, to_utc, vote

state = {"offset": 1}
for minute in (5, 10, 15):
    published = datetime(2026, 10, 25, 1, minute, tzinfo=UTC)
    modified = int(published.timestamp())
    measured = (published - timedelta(minutes=4)).replace(tzinfo=None)
    rows = [{"ind_kli": i, "minuta": measured.isoformat()} for i in range(1, 5)]
    offset = confirm(state, modified, vote(modified, rows))
    if offset is None:
        print(published.isoformat(), "hold batch")
    else:
        observation = to_utc(rows[0]["minuta"], offset)
        print(
            published.isoformat(),
            "accepted",
            datetime.fromtimestamp(observation, UTC).isoformat(),
        )
