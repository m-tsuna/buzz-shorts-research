"""history.py（送った動画の記録）の単体テスト。本物の data/history.csv は使わない。"""

from datetime import date

import config
import history


def v(id_, **kw):
    d = {"id": id_, "title": "た", "channel": "c", "duration": 30, "views": 1000,
         "views_per_day": 500.4, "published_at": "2026-11-03T00:00:00Z"}
    d.update(kw)
    return d


def test_write_and_read(tmp_path):
    path = tmp_path / "data" / "history.csv"
    assert history.load(path) == []                   # まだ無いときは空
    rows = history.make_rows(date(2026, 12, 2), [v("a"), v("b")], {"a": "時短・作り置き"})
    history.append(rows, path)
    history.append(history.make_rows(date(2026, 12, 3), [v("c")], {}), path)
    loaded = history.load(path)
    assert [r["video_id"] for r in loaded] == ["a", "b", "c"]
    assert loaded[0]["genre"] == "時短・作り置き" and loaded[1]["genre"] == config.UNKNOWN_GENRE
    assert loaded[0]["views_per_day"] == "500"
    assert history.sent_ids(loaded) == {"a", "b", "c"}


def test_rows_are_sent_videos_in_order():
    # 記録するのは送った動画だけ。rank は送った順の番号
    rows = history.make_rows(date(2026, 12, 2), [v("z"), v("y")], {})
    assert [(r["video_id"], r["rank"], r["sent"]) for r in rows] == [("z", 1, 1), ("y", 2, 1)]


def test_no_picks():
    assert history.make_rows(date(2026, 12, 2), [], {}) == []


def test_old_rows_still_count_as_sent():
    # 11-30 までの記録（上位10本の行 sent=0 が混ざる）も読める。送ったのは sent=1 だけ
    rows = [{"video_id": "top", "sent": "0"}, {"video_id": "pick", "sent": "1"}]
    assert history.sent_ids(rows) == {"pick"}
