"""Snapshot supplemental playlist membership before transcript or model work."""
import gzip
import json
import os
from datetime import datetime, timezone

from src.fetch import ROOT, fetch_playlist_videos, get_youtube_client, load_config, save_json


def main():
    folder = ROOT / "backlog-research"
    with gzip.open(folder / "scope.jsonl.gz", "rt", encoding="utf-8") as stream:
        frozen = {json.loads(line)[0] for line in stream}
    youtube = get_youtube_client(os.environ["YOUTUBE_API_KEY"])
    for playlist in load_config().get("subsequent_playlist_ids", []):
        # Fetch all pages first. A failed request preserves the last complete snapshot.
        rows = fetch_playlist_videos(youtube, playlist)
        by_id = {"yt:" + row["video_id"]: row["title"] for row in rows}
        path = folder / "subsequent" / ("live-" + playlist + ".json")
        previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        known = previous.get("seen", {})
        seed = folder / "subsequent" / ("playlist-" + playlist + ".json")
        if seed.exists():
            for item in json.loads(seed.read_text(encoding="utf-8")).get("videos", []):
                known.setdefault(item["id"], item["title"])
        known.update(by_id)
        save_json(path, {"playlist_id": playlist, "checked_at": datetime.now(timezone.utc).isoformat(),
                         "returned_rows": len(rows), "current_ids": sorted(by_id),
                         "seen": known, "frozen_overlap": sorted(frozen.intersection(known)),
                         "analysis_credit": 0})


if __name__ == "__main__":
    main()
