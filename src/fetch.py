"""
src/fetch.py  —  YouTube playlist fetch + transcript pull + news classification.
Run with:  python -m src.fetch
"""
from __future__ import annotations

import json
import logging
import os
import re
import sys
import time
from datetime import datetime, timezone, timedelta
from pathlib import Path
from urllib.parse import urlparse

import pytz
from dateutil import parser as dateutil_parser
from googleapiclient.discovery import build
from src.source_inputs import collect as collect_sources

from src.analyze_batch import create_news_summary

# ── logging ──────────────────────────────────────────────────────────────────
logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s  %(levelname)s  %(message)s",
    datefmt="%Y-%m-%dT%H:%M:%S",
)
log = logging.getLogger(__name__)

# ── paths ─────────────────────────────────────────────────────────────────────
ROOT = Path(__file__).parent.parent
CONFIG_PATH = ROOT / "config.json"
DATA_DIR = ROOT / "data"
PENDING_DIR = DATA_DIR / "_pending"
SKILLS_JSON = DATA_DIR / "skills.json"
TOOLS_JSON = DATA_DIR / "tools.json"
CONNECTORS_JSON = DATA_DIR / "connectors.json"
STATUS_JSON = DATA_DIR / "status.json"
DAILY_JSON = DATA_DIR / "daily_news.json"
WEEKLY_JSON = DATA_DIR / "weekly_news.json"
MONTHLY_JSON = DATA_DIR / "monthly_news.json"

EASTERN = pytz.timezone("America/New_York")
MAX_TRANSCRIPT_CHARS = 80000


# ── helpers ───────────────────────────────────────────────────────────────────
def load_config() -> dict:
    with open(CONFIG_PATH, encoding="utf-8") as fh:
        return json.load(fh)


def load_skills() -> dict:
    if SKILLS_JSON.exists():
        with open(SKILLS_JSON, encoding="utf-8") as fh:
            return json.load(fh)
    return {"videos_seen": [], "skills": []}


def load_status() -> dict:
    """Read existing status.json (to preserve cumulative analyze-stage counters)."""
    if STATUS_JSON.exists():
        try:
            with open(STATUS_JSON, encoding="utf-8") as fh:
                return json.load(fh)
        except Exception:
            return {}
    return {}


def save_json(path: Path, obj: object) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8") as fh:
        json.dump(obj, fh, ensure_ascii=False, indent=2)


def count_entries(path: Path, key: str) -> int:
    """Ground-truth element count, read fresh from disk — no script currently
    updates status.json's total_tools/total_connectors after analyze adds
    elements, so those fields sit permanently stale (data/improvement_suggestions.json
    #f3a7d9e1b6 / #9a4e7b2d8f / #d7e1f3a9b2). Recomputing here on every fetch run
    (same pattern as total_skills below) makes them self-healing instead."""
    if not path.exists():
        return 0
    try:
        with open(path, encoding="utf-8") as fh:
            data = json.load(fh)
        return len(data.get(key, []))
    except Exception:
        return 0


# ── YouTube API ───────────────────────────────────────────────────────────────
def get_youtube_client(api_key: str):
    return build("youtube", "v3", developerKey=api_key, cache_discovery=False)


def fetch_playlist_videos(youtube, playlist_id: str) -> list[dict]:
    """Fetch ALL videos from a playlist; returns list of raw video dicts."""
    videos = []
    page_token = None

    while True:
        request = youtube.playlistItems().list(
            part="snippet,contentDetails",
            playlistId=playlist_id,
            maxResults=50,
            pageToken=page_token,
        )
        response = request.execute(num_retries=4)

        for item in response.get("items", []):
            snippet = item.get("snippet", {})
            video_id = snippet.get("resourceId", {}).get("videoId", "")
            if not video_id:
                continue
            videos.append(
                {
                    "video_id": video_id,
                    "title": snippet.get("title", ""),
                    "description": snippet.get("description", ""),
                    "publishedAt": snippet.get("publishedAt", ""),
                    "channel_name": snippet.get("videoOwnerChannelTitle", ""),
                }
            )

        page_token = response.get("nextPageToken")
        if not page_token:
            break

    log.info("Fetched %d videos from playlist %s", len(videos), playlist_id)
    return videos


# ── transcript ────────────────────────────────────────────────────────────────
def _snippets_to_text(fetched) -> str:
    """
    Join transcript snippets to plain text, tolerant of both library generations:
      • youtube-transcript-api >= 1.0  → iterable of FetchedTranscriptSnippet (`.text`)
      • youtube-transcript-api 0.6.x   → list[dict] with an entry["text"] key
    """
    parts: list[str] = []
    for s in fetched:
        if hasattr(s, "text"):
            parts.append(s.text or "")
        elif isinstance(s, dict):
            parts.append(s.get("text", "") or "")
    return " ".join(p for p in parts if p)


def fetch_transcript(
    video_id: str, title: str, description: str, languages: list[str]
) -> tuple[str, str, str]:
    """
    Try a real transcript in each language in `languages` order (e.g. ["en", "he"]),
    preferring manually-created over auto-generated.  Fallbacks: description, then title.

    Works with BOTH youtube-transcript-api generations:
      • 1.x  — instance API:  YouTubeTranscriptApi().list(id) / .fetch(id, languages=...)
      • 0.6.x — classmethods: YouTubeTranscriptApi.list_transcripts(id)
    The old 0.6.x classmethods were REMOVED in 1.0, so calling list_transcripts() on a
    1.x install raises AttributeError — which is exactly what silently forced every video
    onto the description/title fallback before this fix.

    The text is returned EXACTLY as YouTube provides it — never edited, translated,
    or rephrased — truncated to the first MAX_TRANSCRIPT_CHARS characters.

    Returns (text, lang, source):
      lang   = transcript language code actually used ("en"/"he"/...), "" for a fallback
      source = "transcript" | "description" | "title"
    """
    try:
        from youtube_transcript_api import YouTubeTranscriptApi

        api = None
        transcript_list = None
        if hasattr(YouTubeTranscriptApi, "list_transcripts"):
            # 0.6.x classmethod API
            try:
                transcript_list = YouTubeTranscriptApi.list_transcripts(video_id)
            except Exception:
                transcript_list = None
        else:
            # 1.x instance API
            api = YouTubeTranscriptApi()
            try:
                transcript_list = api.list(video_id)
            except Exception:
                transcript_list = None

        # Preferred path: pick the requested language, manual before auto-generated.
        if transcript_list is not None:
            for lang in languages:
                transcript = None
                try:
                    transcript = transcript_list.find_manually_created_transcript([lang])
                except Exception:
                    try:
                        transcript = transcript_list.find_generated_transcript([lang])
                    except Exception:
                        transcript = None
                if transcript is not None:
                    raw = _snippets_to_text(transcript.fetch())
                    if raw.strip():
                        log.info("Using %s transcript for %s", lang, video_id)
                        return raw[:MAX_TRANSCRIPT_CHARS], lang, "transcript"

        # Fallback path (1.x): direct fetch honoring language order — catches transcripts
        # the find_* helpers missed (e.g. auto-translated tracks).
        if api is not None:
            try:
                raw = _snippets_to_text(api.fetch(video_id, languages=languages))
                if raw.strip():
                    used = languages[0] if languages else ""
                    log.info("Using direct-fetch transcript for %s", video_id)
                    return raw[:MAX_TRANSCRIPT_CHARS], used, "transcript"
            except Exception:
                pass

    except Exception as exc:
        log.warning("Transcript unavailable for %s: %s", video_id, exc)

    # fallback to description
    if description and description.strip():
        log.info("Using description as transcript for %s", video_id)
        return description.strip()[:MAX_TRANSCRIPT_CHARS], "", "description"

    # final fallback: title
    log.info("Using title as transcript for %s", video_id)
    return title.strip()[:MAX_TRANSCRIPT_CHARS], "", "title"


# ── description links ──────────────────────────────────────────────────────────
_URL_RE = re.compile(r"https?://[^\s<>\"']+", re.IGNORECASE)
_TRAILING_PUNCT = ".,;:!?\"'"


def extract_links(description: str, denylist: list[str], max_links: int) -> list[str]:
    """
    Pull AI-resource candidate URLs out of a video description, DETERMINISTICALLY
    (no network, no tokens). Strips trailing sentence punctuation, balance-trims a
    wrapping ')' or ']', de-duplicates preserving order, drops links whose host
    equals or is a subdomain of any `denylist` entry (social / store / donation
    domains), and caps the result at `max_links`. The analyze stage (CLAUDE.md) is
    what decides which of these are actually AI-relevant and worth following.
    """
    if not description:
        return []
    deny = {d.lower().lstrip(".") for d in (denylist or [])}
    seen: set[str] = set()
    out: list[str] = []
    for raw in _URL_RE.findall(description):
        url = raw.rstrip(_TRAILING_PUNCT)
        # trim an unbalanced trailing ) or ] (URL wrapped in parens/brackets)
        while url and url[-1] in ")]":
            if url[-1] == ")" and url.count("(") < url.count(")"):
                url = url[:-1].rstrip(_TRAILING_PUNCT)
            elif url[-1] == "]" and url.count("[") < url.count("]"):
                url = url[:-1].rstrip(_TRAILING_PUNCT)
            else:
                break
        if not url or url in seen:
            continue
        try:
            host = (urlparse(url).hostname or "").lower()
        except Exception:
            continue
        if not host:
            continue
        if host.startswith("www."):
            host = host[4:]
        if any(host == d or host.endswith("." + d) for d in deny):
            continue
        seen.add(url)
        out.append(url)
        if max_links and len(out) >= max_links:
            break
    return out


# ── "the surroundings": stats, tags, duration, top comments ─────────────────────
def fetch_video_details(youtube, video_ids: list[str]) -> dict[str, dict]:
    """
    Batch `videos.list` (50 IDs/call) to pull what the playlistItems snippet does NOT
    give us: view/like/comment counts, duration, tags, the AUTHORITATIVE full description
    (playlistItems can truncate long descriptions), and the YouTube category id.

    Cheap on quota: 1 unit per 50 videos. Returns {video_id: {...}}; missing/private
    videos are simply absent. Never raises — a failed chunk is logged and skipped.
    """
    out: dict[str, dict] = {}
    if not video_ids:
        return out
    for i in range(0, len(video_ids), 50):
        chunk = video_ids[i : i + 50]
        try:
            resp = (
                youtube.videos()
                .list(part="statistics,contentDetails,snippet", id=",".join(chunk), maxResults=50)
                .execute()
            )
        except Exception as exc:  # noqa: BLE001 — never let enrichment break the fetch
            log.warning("videos.list failed for a chunk of %d: %s", len(chunk), exc)
            continue
        for item in resp.get("items", []):
            vid = item.get("id", "")
            if not vid:
                continue
            stats = item.get("statistics", {}) or {}
            content = item.get("contentDetails", {}) or {}
            snip = item.get("snippet", {}) or {}

            def _int(v):
                try:
                    return int(v)
                except (TypeError, ValueError):
                    return None  # likes/comments can be hidden → unknown, not zero

            out[vid] = {
                "stats": {
                    "views": _int(stats.get("viewCount")),
                    "likes": _int(stats.get("likeCount")),
                    "comments": _int(stats.get("commentCount")),
                },
                "duration": content.get("duration", ""),  # ISO-8601, e.g. "PT12M3S"
                "tags": snip.get("tags", []) or [],
                "full_description": snip.get("description", "") or "",
                "category_id": snip.get("categoryId", ""),
            }
    return out


def fetch_top_comments(youtube, video_id: str, max_comments: int) -> list[dict]:
    """
    Pull the most-relevant top-level comments for one video (and the single most-liked
    creator/other reply per thread when present). Comments routinely hold the REAL tool
    name, version corrections, pricing, and creator-posted links — i.e. a chunk of
    "everything the surroundings offer" that the transcript alone misses.

    Graceful by design: comments-disabled, age-restricted, or private videos return [].
    1 quota unit per call. The transcript is never touched — this is a SEPARATE signal.
    """
    if max_comments <= 0:
        return []
    out: list[dict] = []
    try:
        resp = (
            youtube.commentThreads()
            .list(
                part="snippet,replies",
                videoId=video_id,
                order="relevance",
                maxResults=min(max_comments, 100),
                textFormat="plainText",
            )
            .execute()
        )
    except Exception as exc:  # noqa: BLE001 — disabled/age-restricted comments are normal
        log.info("Comments unavailable for %s: %s", video_id, exc)
        return []
    for item in resp.get("items", []):
        top = (
            item.get("snippet", {}).get("topLevelComment", {}).get("snippet", {})
        )
        if not top:
            continue
        entry = {
            "author": top.get("authorDisplayName", ""),
            "text": top.get("textDisplay", ""),
            "likes": int(top.get("likeCount", 0) or 0),
        }
        replies = item.get("replies", {}).get("comments", []) or []
        if replies:
            best = max(
                replies,
                key=lambda r: int(r.get("snippet", {}).get("likeCount", 0) or 0),
            )
            rs = best.get("snippet", {})
            entry["top_reply"] = {
                "author": rs.get("authorDisplayName", ""),
                "text": rs.get("textDisplay", ""),
                "likes": int(rs.get("likeCount", 0) or 0),
            }
        out.append(entry)
        if len(out) >= max_comments:
            break
    return out


# ── news classification ───────────────────────────────────────────────────────
def classify_news(videos: list[dict], run_time_utc: datetime) -> tuple[list, list, list]:
    """
    Returns (daily, weekly, monthly) lists.
    Each entry: video dict + a summary.

    The summary is filled immediately from the video's description/title (the same
    deterministic fallback analyze_batch.py uses), not left blank — a video's
    description/title is already known at fetch time, so there is no reason to make
    a news card wait on the (often days-backlogged) analyze stage for a summary to
    appear at all. `summary_quality='auto'` marks it as this cheap fallback; the
    analyze stage (process_video.py / analyze_batch.py) still upgrades it to a real
    AI-written summary (`summary_quality='ai'`) once that video is actually analyzed
    — see the `!= 'ai'` overwrite guard in both of those files. Added away-fire 144
    after `data/{daily,weekly,monthly}_news.json` were found 100% empty-summary
    (1098/1098 entries) — see improvement suggestion b3a7d1f5e8.
    """
    run_eastern = run_time_utc.astimezone(EASTERN)
    daily, weekly, monthly = [], [], []

    for v in videos:
        pub_str = v.get("publishedAt", "")
        if not pub_str:
            continue
        try:
            pub_dt = dateutil_parser.isoparse(pub_str)
            if pub_dt.tzinfo is None:
                pub_dt = pub_dt.replace(tzinfo=timezone.utc)
            pub_eastern = pub_dt.astimezone(EASTERN)
        except Exception:
            continue

        age_hours = (run_eastern - pub_eastern).total_seconds() / 3600.0

        entry = {
            "video_id": v["video_id"],
            "title": v["title"],
            "channel_name": v.get("channel_name", ""),
            "publishedAt": pub_str,
            "summary": create_news_summary(v["title"], v.get("description", ""), ""),
            "summary_quality": "auto",
        }

        if age_hours <= 24:
            daily.append((pub_eastern, entry))
        elif age_hours <= 7 * 24:
            weekly.append((pub_eastern, entry))
        elif age_hours <= 30 * 24:
            monthly.append((pub_eastern, entry))
        # else: excluded

    # sort newest → oldest
    daily_sorted = [e for _, e in sorted(daily, key=lambda x: x[0], reverse=True)]
    weekly_sorted = [e for _, e in sorted(weekly, key=lambda x: x[0], reverse=True)]
    monthly_sorted = [e for _, e in sorted(monthly, key=lambda x: x[0], reverse=True)]
    return daily_sorted, weekly_sorted, monthly_sorted


def build_news_file(run_time_utc: datetime, entries: list[dict], window_label: str) -> dict:
    run_eastern = run_time_utc.astimezone(EASTERN)
    if entries:
        oldest = entries[-1]["publishedAt"]
        newest = entries[0]["publishedAt"]
    else:
        oldest = newest = ""
    return {
        "header": {
            "run_time": run_eastern.isoformat(),
            "window": window_label,
            "covered_from": oldest,
            "covered_to": newest,
        },
        "entries": entries,
    }


# ── main ──────────────────────────────────────────────────────────────────────
def main() -> None:
    PENDING_DIR.mkdir(parents=True, exist_ok=True)
    (DATA_DIR / "processed").mkdir(parents=True, exist_ok=True)

    # load config
    cfg = load_config()
    playlist_id = cfg.get("playlist_id", "")
    rate_limit = float(cfg.get("rate_limit_seconds", 0.5))
    languages = cfg.get("transcript_languages", ["en"])
    run_interval = float(cfg.get("run_interval_hours", 48))
    lf_cfg = cfg.get("link_following", {}) or {}
    lf_enabled = bool(lf_cfg.get("enabled", True))
    lf_denylist = lf_cfg.get("denylist_domains", [])
    lf_max_links = int(lf_cfg.get("max_links_per_video", 3))

    # "everything the surroundings offer" — stats / tags / duration / top comments
    ex_cfg = cfg.get("extraction", {}) or {}
    capture_stats = bool(ex_cfg.get("capture_stats", True))
    capture_comments = bool(ex_cfg.get("capture_comments", True))
    max_comments = int(ex_cfg.get("max_comments", 15))

    # read API key from env — never hardcode
    api_key = os.environ.get("YOUTUBE_API_KEY", "")
    if not api_key:
        log.error("YOUTUBE_API_KEY environment variable not set. Aborting.")
        sys.exit(1)

    # load already-seen IDs
    skills_data = load_skills()
    seen_ids: set[str] = set(skills_data.get("videos_seen", []))
    already_seen_count: int = len(seen_ids)
    total_skills: int = len(skills_data.get("skills", []))

    # preserve cumulative analyze-stage counter across runs
    prev_status = load_status()
    total_videos_analyzed: int = int(prev_status.get("total_videos_analyzed", 0))

    run_time_utc = datetime.now(timezone.utc)
    run_eastern = run_time_utc.astimezone(EASTERN)
    next_run_utc = run_time_utc + timedelta(hours=run_interval)
    no_transcript_count = 0
    log.info("Run started at %s", run_time_utc.isoformat())

    # fetch playlist
    youtube = get_youtube_client(api_key)
    all_videos = collect_sources(youtube, cfg, fetch_playlist_videos)

    # filter to new videos
    new_videos = [v for v in all_videos if v["video_id"] not in seen_ids]
    log.info("%d new videos (out of %d total)", len(new_videos), len(all_videos))

    if not new_videos:
        log.info("No new videos found — nothing to process.")
        # still update news classification + status
    else:
        # One batched videos.list for the whole new set (cheap: 1 unit / 50 videos).
        details = (
            fetch_video_details(youtube, [v["video_id"] for v in new_videos])
            if capture_stats else {}
        )
        for v in new_videos:
            vid = v["video_id"]
            log.info("Processing video %s: %s", vid, v["title"])
            time.sleep(rate_limit)

            transcript, lang, source = fetch_transcript(
                vid, v["title"], v["description"], languages
            )
            if source != "transcript":
                no_transcript_count += 1

            d = details.get(vid, {})
            # Prefer the authoritative full description from videos.list (playlistItems
            # can truncate); fall back to the snippet we already have.
            full_desc = d.get("full_description") or v["description"]
            top_comments = (
                fetch_top_comments(youtube, vid, max_comments)
                if capture_comments else []
            )

            pending_record = {
                "video_id": vid,
                "title": v["title"],
                "description": full_desc,
                "publishedAt": v["publishedAt"],
                "channel_name": v.get("channel_name", ""),
                "source_playlists": v.get("source_playlists", []),
                "discovered_via": v.get("discovered_via", "playlist"),
                "transcript": transcript,
                "transcript_lang": lang,
                "transcript_source": source,
                "links": (
                    extract_links(full_desc, lf_denylist, lf_max_links)
                    if lf_enabled else []
                ),
                # "the surroundings" — separate signals; transcript stays verbatim
                "stats": d.get("stats", {}),
                "tags": d.get("tags", []),
                "duration": d.get("duration", ""),
                "category_id": d.get("category_id", ""),
                "top_comments": top_comments,
                "fetched_at": run_time_utc.isoformat(),
            }
            save_json(PENDING_DIR / f"{vid}.json", pending_record)
            log.info(
                "Wrote pending record for %s (source=%s, comments=%d, views=%s)",
                vid, source, len(top_comments), d.get("stats", {}).get("views"),
            )

        # update seen IDs
        new_ids = [v["video_id"] for v in new_videos]
        skills_data["videos_seen"] = list(seen_ids | set(new_ids))
        save_json(SKILLS_JSON, skills_data)

    # ── Tab 5: news classification (ALL playlist videos, every run) ───────────
    daily, weekly, monthly = classify_news(all_videos, run_time_utc)

    # preserve existing (possibly upgraded) summaries — classify_news() now always
    # produces a fresh 'auto' summary on every run, so this must NOT blindly keep-if-
    # new-is-empty anymore (new is never empty). Instead: whenever a prior run already
    # recorded a summary for this video_id, keep THAT one (and its quality metadata)
    # rather than the freshly recomputed one, so a real AI-written summary
    # (summary_quality='ai', written by process_video.py/analyze_batch.py once the
    # video is analyzed) is never overwritten by this run's cheap recompute.
    def merge_summaries(new_entries: list[dict], existing_path: Path) -> list[dict]:
        if not existing_path.exists():
            return new_entries
        try:
            with open(existing_path, encoding="utf-8") as fh:
                old = json.load(fh)
            old_by_id = {e["video_id"]: e for e in old.get("entries", [])}
            for e in new_entries:
                old_e = old_by_id.get(e["video_id"])
                if old_e and old_e.get("summary"):
                    e["summary"] = old_e["summary"]
                    for k in ("summary_quality", "video_quality_score", "low_quality_source"):
                        if k in old_e:
                            e[k] = old_e[k]
        except Exception:
            pass
        return new_entries

    daily = merge_summaries(daily, DAILY_JSON)
    weekly = merge_summaries(weekly, WEEKLY_JSON)
    monthly = merge_summaries(monthly, MONTHLY_JSON)

    save_json(DAILY_JSON, build_news_file(run_time_utc, daily, "last 24 hours"))
    save_json(WEEKLY_JSON, build_news_file(run_time_utc, weekly, "last 7 days"))
    save_json(MONTHLY_JSON, build_news_file(run_time_utc, monthly, "last 30 days"))
    log.info(
        "News: daily=%d  weekly=%d  monthly=%d",
        len(daily), len(weekly), len(monthly),
    )

    # ── status.json ──────────────────────────────────────────────────────────
    pending_count = len(list(PENDING_DIR.glob("*.json")))

    # ── catch-up protocol (massive-addition handling) ─────────────────────────
    # When a big batch of new videos lands at once (e.g. you merge another playlist),
    # switch the analyze stage into "catch-up mode": large batches, newest-first, and a
    # */30 sprint cron that drains the backlog back-to-back, then auto-returns to normal.
    # The live switch lives in data/catch_up.json:
    #   mode = "auto" (default) | "forced_on" | "forced_off"   (set via the MCP tool)
    # Activation is automatic here on a surge; deactivation happens in analyze.yml when
    # data/_pending empties. Everything is free (public Actions + your subscription token).
    cu_cfg = cfg.get("catch_up", {})
    cu_enabled = bool(cu_cfg.get("enabled", True))
    surge_threshold = int(cu_cfg.get("surge_threshold", 100))
    cu_path = DATA_DIR / "catch_up.json"
    try:
        cu_state = json.load(open(cu_path, encoding="utf-8")) if cu_path.exists() else {}
    except Exception:
        cu_state = {}
    cu_mode = cu_state.get("mode", "auto")
    cu_prev_active = bool(cu_state.get("active", False))
    cu_reason = cu_state.get("reason", "")
    new_count = len(new_videos)

    if not cu_enabled:
        cu_active = False
        cu_reason = ""
    elif cu_mode == "forced_off":
        cu_active = False
        cu_reason = "manual: forced off"
    elif cu_mode == "forced_on":
        cu_active = True
        cu_reason = "manual: forced on"
    elif new_count >= surge_threshold:                 # auto: a surge just landed
        cu_active = True
        cu_reason = f"auto: {new_count} new videos in one fetch (>= {surge_threshold})"
        cu_state["activated_at"] = run_time_utc.isoformat()
        cu_state["pending_at_activation"] = pending_count
    elif cu_prev_active and pending_count > 0:          # auto: still draining a backlog
        cu_active = True
        cu_reason = cu_reason or "auto: draining backlog"
    else:
        cu_active = False
        cu_reason = ""

    cu_state.update({
        "active": cu_active,
        "mode": cu_mode,
        "reason": cu_reason,
        "surge_threshold": surge_threshold,
        "batch_size": int(cu_cfg.get("batch_size", 1000)),
        "order": cu_cfg.get("order", "newest_first"),
        "last_new_count": new_count,
        "last_pending": pending_count,
        "updated_at": run_time_utc.isoformat(),
    })
    save_json(cu_path, cu_state)
    if cu_active:
        log.info("CATCH-UP active (%s) — %d pending", cu_reason, pending_count)

    # The fetch stage INITIALIZES the run report.  The analyze stage (driven by
    # CLAUDE.md) updates analyzed_this_run / skipped_not_relevant / errors and
    # increments the cumulative total_videos_analyzed as it works through pending/.
    # Transcript-fallback health (data/improvement_suggestions.json #a7d3c6e041, fire 145):
    # when a majority of this run's new videos have no real transcript, every one of them
    # falls back to analyzing just the title+description — a real, silent quality drop the
    # dashboard previously had no way to surface. Only judged against a run that actually
    # found new videos; a 0-new-video run has nothing to be degraded about.
    transcript_fallback_rate = (
        no_transcript_count / len(new_videos) if new_videos else 0.0
    )
    transcript_health = (
        "degraded" if (new_videos and transcript_fallback_rate > 0.5) else "ok"
    )

    status = dict(prev_status) if isinstance(prev_status, dict) else {}
    status.update({
        "transcript_health": transcript_health,
        "transcript_fallback_rate": round(transcript_fallback_rate, 3),
        "last_run": run_time_utc.isoformat(),
        "last_fetch": run_time_utc.isoformat(),
        "next_run": next_run_utc.isoformat(),
        "videos_seen": len(skills_data.get("videos_seen", [])),
        "total_skills": total_skills,
        "total_tools": count_entries(TOOLS_JSON, "tools"),
        "total_connectors": count_entries(CONNECTORS_JSON, "connectors"),
        "total_videos_analyzed": total_videos_analyzed,
        "new_videos_this_run": len(new_videos),
        "pending_count": pending_count,
        "catch_up": {
            "active": cu_active,
            "reason": cu_reason,
            "pending": pending_count,
            "activated_at": cu_state.get("activated_at", ""),
        },
        "run_report": {
            "run_time": run_eastern.isoformat(),
            "timezone": "America/New_York",
            "total_in_playlist": len(all_videos),
            "already_seen": already_seen_count,
            "new_found": len(new_videos),
            "no_transcript": no_transcript_count,
            "pending_to_analyze": pending_count,
            "analyzed_this_run": 0,
            "skipped_not_relevant": 0,
            "errors": 0,
        },
        "paths": {
            "pending": str(PENDING_DIR),
            "skills_json": str(SKILLS_JSON),
            "daily_news": str(DAILY_JSON),
            "weekly_news": str(WEEKLY_JSON),
            "monthly_news": str(MONTHLY_JSON),
        },
    })
    save_json(STATUS_JSON, status)
    log.info("Status written to %s", STATUS_JSON)
    log.info("Fetch stage complete.")


if __name__ == "__main__":
    main()
