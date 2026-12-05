"""Append public stats (views, likes, comments) of our posted Shorts to knowledge/performance.csv.

  python tools/fetch_stats.py
Reads profile URLs from knowledge/channels.json, lists the latest videos with yt-dlp and matches each one to an
episode by its title (episodes/*.json "title"). Run weekly by .github/workflows/stats.yml.
"""
import csv
import datetime as dt
import json
import subprocess
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
KB = ROOT / "knowledge"


def norm(s: str) -> str:
    return "".join(ch for ch in s.lower() if ch.isalnum())


def titles() -> dict:
    out = {}
    for f in sorted((ROOT / "episodes").glob("*.json")):
        ep = json.loads(f.read_text())
        for lang, t in ep.get("title", {}).items():
            out[norm(t)[:40]] = (ep["id"], lang)
    return out


def videos(url: str, limit: int = 40) -> list:
    r = subprocess.run(["yt-dlp", "--flat-playlist", "--playlist-end", str(limit), "-J", url],
                       capture_output=True, text=True, timeout=600)
    if r.returncode != 0:
        print("yt-dlp failed for", url, r.stderr[-300:])
        return []
    data = json.loads(r.stdout)
    return data.get("entries") or []


def details(url: str) -> dict:
    r = subprocess.run(["yt-dlp", "--skip-download", "-J", url], capture_output=True, text=True, timeout=300)
    return json.loads(r.stdout) if r.returncode == 0 else {}


def main():
    ch = json.loads((KB / "channels.json").read_text())
    known = titles()
    today = dt.date.today().isoformat()
    rows = []
    for key, platform, suffix in (("youtube_en", "youtube", "/shorts"), ("youtube_pt", "youtube", "/shorts"),
                                  ("tiktok", "tiktok", "")):
        url = ch.get(key)
        if not url:
            continue
        for e in videos(url.rstrip("/") + suffix):
            info = e if e.get("view_count") is not None and e.get("like_count") is not None else (details(e.get("url") or e.get("webpage_url", "")) or e)
            title = info.get("title") or info.get("description") or ""
            ep = next((v for k, v in known.items() if k and k in norm(title)), None)
            rows.append([today, ep[0] if ep else "", ep[1] if ep else "", platform, info.get("view_count", ""),
                         info.get("like_count", ""), info.get("comment_count", ""), info.get("repost_count", ""), "",
                         (title[:60] if not ep else "")])
    with open(KB / "performance.csv", "a", newline="") as f:
        csv.writer(f).writerows(rows)
    print(f"added {len(rows)} rows")


if __name__ == "__main__":
    main()
