"""Snapshot supplemental playlist membership before transcript or model work."""
import gzip
import json
import os
from datetime import datetime, timezone

from src.fetch import ROOT, get_youtube_client, load_config, save_json


def fetch_snapshot(youtube, playlist):
    rows = []
    inaccessible = []
    page_token = None
    page_count = 0
    while True:
        request = youtube.playlistItems().list(
            part="snippet,contentDetails", playlistId=playlist, maxResults=50,
            pageToken=page_token,
        )
        # googleapiclient retries transient HTTP failures with exponential backoff.
        response = request.execute(num_retries=4)
        page_count += 1
        for position, item in enumerate(response.get("items", [])):
            snippet = item.get("snippet", {})
            video_id = (item.get("contentDetails", {}).get("videoId")
                        or snippet.get("resourceId", {}).get("videoId", ""))
            title = snippet.get("title", "")
            if not video_id or title in {"Deleted video", "Private video"}:
                inaccessible.append({
                    "page": page_count, "position": position,
                    "playlist_item_id": item.get("id", ""),
                    "video_id": video_id or None,
                    "reason": title or "missing_video_id",
                })
                continue
            rows.append({"video_id": video_id, "title": title})
        page_token = response.get("nextPageToken")
        if not page_token:
            return rows, page_count, inaccessible


def main():
    folder = ROOT / "backlog-research"
    with gzip.open(folder / "scope.jsonl.gz", "rt", encoding="utf-8") as stream:
        frozen = {json.loads(line)[0] for line in stream}
    youtube = get_youtube_client(os.environ["YOUTUBE_API_KEY"])
    for playlist in load_config().get("subsequent_playlist_ids", []):
        # Fetch all pages first. A failed request preserves the last complete snapshot.
        rows, page_count, inaccessible = fetch_snapshot(youtube, playlist)
        by_id = {"yt:" + row["video_id"]: row["title"] for row in rows}
        duplicates = len(rows) - len(by_id)
        path = folder / "subsequent" / ("live-" + playlist + ".json")
        previous = json.loads(path.read_text(encoding="utf-8")) if path.exists() else {}
        known = previous.get("seen", {})
        seed = folder / "subsequent" / ("playlist-" + playlist + ".json")
        if seed.exists():
            for item in json.loads(seed.read_text(encoding="utf-8")).get("videos", []):
                known.setdefault(item["id"], item["title"])
        known.update(by_id)
        save_json(path, {
            "playlist_id": playlist,
            "checked_at": datetime.now(timezone.utc).isoformat(),
            "pages_read": page_count,
            "retry_policy": {"transient_http_retries_per_page": 4,
                             "backoff": "googleapiclient exponential backoff"},
            "returned_rows": len(rows),
            "duplicate_occurrences": duplicates,
            "inaccessible": inaccessible,
            "current_ids": sorted(by_id),
            "seen": known,
            "frozen_overlap": sorted(frozen.intersection(known)),
            "analysis_credit": 0,
        })


if __name__ == "__main__":
    main()
