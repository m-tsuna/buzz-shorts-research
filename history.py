"""送った動画の記録（data/history.csv）の読み書き（通信しない）。

1行＝送った動画1本（sent は 1、rank は送った順の番号）。同じ動画を二度送らないために使う。
2026-11-30 までは YouTube 全体の上位10本も記録し、日曜にジャンルを集計していた（その行も残っている）。
GitHub Actions が毎朝この記録をコミットするので、「60日間更新が無いと定期実行が止まる」も防げる。
"""

import csv

import config

COLUMNS = ["date", "rank", "video_id", "title", "channel", "duration_sec",
           "views", "views_per_day", "published_at", "genre", "sent"]


def load(path=config.HISTORY_FILE):
    """記録を読む。ファイルがまだ無ければ空のリスト。"""
    try:
        with open(path, newline="", encoding="utf-8") as f:
            return list(csv.DictReader(f))
    except FileNotFoundError:
        return []


def sent_ids(rows):
    """これまでに送った動画の ID の集まり（同じ動画を二度送らないため）。"""
    return {r["video_id"] for r in rows if r.get("sent") == "1"}


def make_rows(today, picks, genres):
    """今日送る動画を、記録の行の形にする。

    picks：今日送る動画（送る順）
    genres：{動画ID: テーマ}
    """
    rows = []
    for rank, v in enumerate(picks, start=1):
        rows.append({
            "date": today.isoformat(),
            "rank": rank,
            "video_id": v["id"],
            "title": v["title"],
            "channel": v["channel"],
            "duration_sec": v["duration"],
            "views": v["views"],
            "views_per_day": round(v["views_per_day"]),
            "published_at": v["published_at"],
            "genre": genres.get(v["id"], config.UNKNOWN_GENRE),
            "sent": 1,
        })
    return rows


def append(rows, path=config.HISTORY_FILE):
    """記録の最後に行を足す。ファイルが無ければ、見出しの行から作る。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    new_file = not path.exists()
    with open(path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=COLUMNS)
        if new_file:
            writer.writeheader()
        writer.writerows(rows)
