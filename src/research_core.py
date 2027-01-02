"""Evidence-first archive workbench. Indexing never earns analysis credit.

The SQLite file is disposable: rebuild it from pinned Git bytes and the append-only
research ledger. No publisher code is imported, no source data is rewritten.
"""
from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import gzip
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import subprocess
import time
from urllib.parse import quote

from src.research_scope import inventory

ROOT = Path(__file__).resolve().parents[1]
FREEZE = "2ce91d7becac95063a9842fd01cf0998b1ae16ea"
SCHEMA = 1


def dump(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def digest(value):
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


class GitStore:
    """Read immutable objects with one Git process instead of thousands of spawns."""
    def __init__(self, root, revision):
        self.revision = subprocess.check_output(
            ["git", "-C", str(root), "rev-parse", revision + "^{commit}"], text=True).strip()
        self.proc = subprocess.Popen(["git", "-C", str(root), "cat-file", "--batch"],
                                     stdin=subprocess.PIPE, stdout=subprocess.PIPE)
        self.cache = {}

    def get(self, path):
        if path not in self.cache:
            if "\n" in path or "\r" in path:
                raise ValueError("Invalid Git path")
            self.proc.stdin.write(f"{self.revision}:{path}\n".encode())
            self.proc.stdin.flush()
            header = self.proc.stdout.readline().decode().strip()
            if header.endswith(" missing"):
                self.cache[path] = None
            else:
                _, kind, size = header.split()
                raw = self.proc.stdout.read(int(size))
                self.proc.stdout.read(1)
                if kind != "blob":
                    raise ValueError("Expected a source blob: " + path)
                self.cache[path] = json.loads(raw.decode("utf-8-sig"))
        return self.cache[path]

    def close(self):
        self.proc.stdin.close()
        self.proc.stdout.close()
        self.proc.wait()


def resolve(store, locator):
    """Resolve every ledger locator without treating array offsets as current IDs."""
    loc, _, fragment = locator.partition("#")
    if loc.startswith(("processed/", "_pending/")):
        path, trail = "data/" + loc, []
    elif loc.startswith("../config/"):
        path, trail = "config.json", loc[len("../config/"):].split("/")
    else:
        name, _, rest = loc.partition("/")
        path, trail = "data/" + name + ".json", rest.split("/") if rest else []
    value = store.get(path)
    if value is None:
        raise ValueError("Missing pinned file: " + path)
    remaining = list(trail)
    while remaining:
        if isinstance(value, list):
            value = value[int(remaining.pop(0))]
        elif isinstance(value, dict):
            # Feed names can themselves contain '/'. Prefer the longest actual key.
            match = next((n for n in range(len(remaining), 0, -1)
                          if "/".join(remaining[:n]) in value), None)
            if match is None:
                raise KeyError("Unresolved locator: " + locator)
            value = value["/".join(remaining[:match])]
            remaining = remaining[match:]
        else:
            raise ValueError("Non-container locator: " + locator)
    if fragment:
        value = value[fragment]
    return path, value


def transcript_kind(record):
    text = record.get("transcript")
    if not isinstance(text, str) or not text.strip():
        return "metadata"
    text = text.strip()
    if text in {str(record.get("title") or "").strip(),
                str(record.get("description") or "").strip()}:
        return "fallback"
    source = record.get("transcript_source", "")
    if source in {"description", "title", "none"}:
        return "fallback"
    if source not in {"transcript", "whisper", "supadata", "youtube", "youtube_captions"}:
        return "unverified_transcript"
    # Length is a routing heuristic, never a proof of completeness or speech.
    if len(text.split()) < 60:
        return "fragment"
    return "transcript_candidate"


def record_text(value):
    if isinstance(value, str):
        return value
    if isinstance(value, dict):
        return "\n".join(str(value[k]) for k in
                         ("title", "name", "skill_name", "description", "summary", "abstract",
                          "prompt_text", "prompt", "text", "content", "transcript", "use_case")
                         if value.get(k))
    return dump(value)


def rows_of(batch):
    return batch if isinstance(batch, list) else batch["items"]


def load_findings(root):
    findings = defaultdict(list)
    for p in sorted((root / "backlog-research/batches").glob("*.json")):
        for i, row in enumerate(rows_of(read(p))):
            subject = row.get("id") or row.get("stable_id")
            if subject:
                findings[subject].append((str(p.relative_to(root)).replace("\\", "/"), i, row))
    return findings


def build(root, target):
    started = time.monotonic()
    ledger = root / "backlog-research"
    expected = read(ledger / "scope-summary.json")
    with gzip.open(ledger / "scope.jsonl.gz", "rt", encoding="utf-8") as stream:
        scope = dict(map(json.loads, stream))
    if len(scope) != expected["ids"] or expected["commit"] != FREEZE:
        raise ValueError("Frozen scope identity changed")
    findings = load_findings(root)
    unknown = set(findings) - set(scope)
    if unknown:
        raise ValueError("Out-of-scope findings: " + repr(sorted(unknown)[:5]))
    subsequent={}
    for path in sorted((ledger/'subsequent-reviews').glob('*.json')):
        for offset,row in enumerate(read(path)):
            if row['id'] in scope or row['id'] in subsequent:
                raise ValueError('Duplicate or frozen record in subsequent ledger')
            subsequent[row['id']]=(path.relative_to(root).as_posix(),offset,row)
    target.parent.mkdir(parents=True, exist_ok=True)
    temp = target.with_suffix(".building.sqlite")
    if temp.exists():
        temp.unlink()
    db = sqlite3.connect(temp)
    db.executescript("""
        CREATE TABLE meta(key TEXT PRIMARY KEY, value TEXT NOT NULL);
        CREATE TABLE subjects(id TEXT PRIMARY KEY, category TEXT NOT NULL, queue TEXT NOT NULL,
            finding_count INTEGER NOT NULL, title TEXT NOT NULL, content_hash TEXT NOT NULL,
            cohort TEXT NOT NULL);
        CREATE TABLE evidence(id INTEGER PRIMARY KEY, subject TEXT NOT NULL, revision TEXT NOT NULL,
            path TEXT NOT NULL, locator TEXT NOT NULL, kind TEXT NOT NULL, sha256 TEXT NOT NULL,
            body TEXT NOT NULL, UNIQUE(subject,revision,locator));
        CREATE INDEX evidence_subject ON evidence(subject);
        CREATE TABLE findings(subject TEXT NOT NULL, path TEXT NOT NULL, offset INTEGER NOT NULL,
            body TEXT NOT NULL, PRIMARY KEY(path,offset));
        CREATE TABLE exceptions(subject TEXT NOT NULL, locator TEXT NOT NULL, reason TEXT NOT NULL);
        CREATE TABLE publisher_matches(subject TEXT NOT NULL, publisher_id TEXT NOT NULL,
            body TEXT NOT NULL, PRIMARY KEY(subject,publisher_id));
        CREATE TABLE leases(subject TEXT PRIMARY KEY, owner TEXT NOT NULL, expires REAL NOT NULL);
        CREATE VIRTUAL TABLE search USING fts5(id UNINDEXED, title, text, tokenize='unicode61');
        CREATE INDEX subject_queue ON subjects(queue,category,id);
        CREATE INDEX subject_hash ON subjects(category,content_hash);
    """)
    frozen, current = GitStore(root, FREEZE), GitStore(root, "HEAD")
    frozen_ids=set(scope)
    latest_scope=inventory(root,current)
    later={k:v for k,v in latest_scope.items() if k not in scope}
    scope.update(later)
    for sid,entry in subsequent.items():
        if sid in later:findings[sid].append(entry)
    routes, errors = Counter(), []
    try:
        for subject, locators in sorted(scope.items()):
            origin=frozen if subject in frozen_ids else current
            category = subject.partition(":")[0]
            evidence, texts, titles, semantic = [], [], [], []
            video = category == "yt"
            for locator in locators:
                try:
                    path, value = resolve(origin, locator)
                except (ValueError, KeyError, IndexError, TypeError) as ex:
                    errors.append((subject, locator, str(ex)))
                    continue
                kind = "catalog_record" if isinstance(value, dict) else "reference"
                if video and locator.startswith(("processed/", "_pending/")) and "#" not in locator:
                    kind = transcript_kind(value)
                body = dump(value)
                evidence.append((subject, origin.revision, path, locator, kind, digest(body), body))
                if isinstance(value, dict):
                    titles.append(str(value.get("title") or value.get("name") or value.get("skill_name") or ""))
                    texts.append(record_text(value))
                    # Index summaries are derivatives, not distinct raw content.
                    if not locator.startswith(("elements_index/", "video_catalog/")):
                        semantic.append(body)
            if video and subject in frozen_ids:
                vid = subject[3:]
                for lane in ("processed", "_pending"):
                    path = f"data/{lane}/{vid}.json"
                    value = current.get(path)
                    if not isinstance(value, dict):
                        continue
                    body = dump(value)
                    evidence.append((subject, current.revision, path, f"{lane}/{vid}.json",
                                     transcript_kind(value), digest(body), body))
                    titles.append(str(value.get("title") or ""))
                    texts.append(record_text(value))
            kinds = {e[4] for e in evidence}
            if subject in subsequent:
                review=subsequent[subject][2]
                if not all(any(a['locator']==e[3] and a['sha256']==e[5] for e in evidence)
                           for a in review['anchors']):
                    findings.pop(subject,None)
            if subject in findings:
                queue = "legacy_finding"
            elif video:
                queue = ("review_transcript" if "transcript_candidate" in kinds else
                         "review_fragment" if "fragment" in kinds else "acquire_video_evidence")
            elif category in {"skill", "tool", "connector", "repo", "model"}:
                queue = "resolve_publisher"
            elif category in {"url", "arxiv"}:
                queue = "retrieve_primary_source"
            elif category in {"search_queries", "youtube_queries", "reddit_subreddits", "playlist", "channel"}:
                queue = "review_source_configuration"
            else:
                queue = "review_stored_record"
            if not evidence:
                queue = "unresolved_locator"
            title = next((t for t in titles if t), subject)
            # Identical descriptions alone do not justify identity or completion reuse.
            content_hash = digest(dump(sorted(set(semantic)))) if semantic else ""
            db.execute("INSERT INTO subjects VALUES(?,?,?,?,?,?,?)",
                       (subject, category, queue, len(findings[subject]), title, content_hash,
                        'frozen' if subject in frozen_ids else 'subsequent'))
            db.executemany("INSERT INTO evidence(subject,revision,path,locator,kind,sha256,body) VALUES(?,?,?,?,?,?,?)", evidence)
            if any(protected_record(json.loads(e[6])) for e in evidence if category in ("archived","prompt")):
                texts=["possible_embedded_secret"]
            db.execute("INSERT INTO search VALUES(?,?,?)", (subject, title, "\n".join(dict.fromkeys(texts))))
            for path, offset, row in findings[subject]:
                db.execute("INSERT INTO findings VALUES(?,?,?,?)", (subject, path, offset, dump(row)))
            routes[queue] += 1
        db.executemany("INSERT INTO exceptions VALUES(?,?,?)", errors)
        originals = read(root / "data/original_sources.json")
        entries = {e["id"]: e for e in originals["entries"]}
        for subject, pub in originals.get("matches", {}).items():
            if subject in scope and pub in entries:
                db.execute("INSERT INTO publisher_matches VALUES(?,?,?)", (subject, pub, dump(entries[pub])))
        from src.archive_papers import index_papers
        index_papers(db,root)
        from src.archive_routes import build as build_routes
        from src.archive_playlist import attach, REVISION as playlist_revision
        playlist_metrics = attach(db,root)
        if playlist_metrics:
            db.row_factory = sqlite3.Row
            for sid, (path,offset,review) in subsequent.items():
                if review.get('snapshot_revision')!=playlist_revision:
                    continue
                if db.execute("SELECT 1 FROM findings WHERE subject=?",(sid,)).fetchone():
                    continue
                validate_review(db,review)
                db.execute('INSERT INTO findings VALUES(?,?,?,?)',(sid,path,offset,dump(review)))
                db.execute("UPDATE subjects SET queue='legacy_finding',finding_count=1 WHERE id=?",(sid,))
            playlist_metrics.update(
                subsequent_finding_subjects=db.execute("SELECT count(*) FROM subjects WHERE cohort='subsequent' AND finding_count>0").fetchone()[0],
                open_subjects=db.execute("SELECT count(*) FROM subjects WHERE finding_count=0").fetchone()[0],
                queues=dict(db.execute("SELECT queue,count(*) FROM subjects GROUP BY queue")))
        navigation = build_routes(db)
        summary = {
            "subsequent_finding_subjects":sum(bool(findings[x]) for x in later),
            "navigation": navigation, "schema_version": SCHEMA, "frozen_revision": FREEZE, "source_revision": current.revision,
            "frozen_subjects": len(frozen_ids), "subsequent_subjects":len(later),
            "total_subjects":len(scope), "legacy_finding_subjects": sum(bool(findings[x]) for x in frozen_ids),
            "frozen_open_subjects":sum(not findings[x] for x in frozen_ids),
            "open_subjects": sum(not findings[x] for x in scope), "queues": dict(routes),
            "locator_errors": len(errors), "indexing_analysis_credit": 0,
            "elapsed_seconds": round(time.monotonic() - started, 3),
            "note": "Legacy findings are preserved, not independently revalidated. Routing and duplicate candidates do not close research subjects.",
        }
        summary.update(playlist_metrics)
        for key, value in summary.items():
            db.execute("INSERT INTO meta VALUES(?,?)", (key, dump(value)))
        db.commit()
        if db.execute("PRAGMA integrity_check").fetchone()[0] != "ok":
            raise ValueError("SQLite integrity failed")
    finally:
        frozen.close()
        current.close()
        db.close()
    temp.replace(target)
    return summary


def open_db(path):
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    return db


def protected_record(value):
    return bool(re.search(r"""(?i)\b(?:api[_-]?key|access[_-]?token|password|secret)\s*=\s*["']?[a-zA-Z0-9_./+-]{16,}""", str(value)))


def subject_detail(db, subject, *, internal=False):
    row = db.execute("SELECT * FROM subjects WHERE id=?", (subject,)).fetchone()
    if row is None:
        raise ValueError("Unknown subject: " + subject)
    result = dict(row)
    for key, table in (("evidence", "evidence"), ("findings", "findings"), ("publishers", "publisher_matches")):
        result[key] = []
        for entry in db.execute(f"SELECT * FROM {table} WHERE subject=?", (subject,)):
            item = dict(entry)
            item["body"] = json.loads(item["body"])
            if key=="evidence" and not internal and protected_record(item["body"]):
                item["body"]={"withheld":"possible_embedded_secret"}
            result[key].append(item)
    return result


def claim(db, queue, count, owner, ttl=3600):
    if count < 1 or count > 1000 or ttl <= 0 or not owner.strip():
        raise ValueError("Invalid lease parameters")
    now = time.time()
    with db:
        db.execute("BEGIN IMMEDIATE")
        db.execute("DELETE FROM leases WHERE expires<=?", (now,))
        ids = [r[0] for r in db.execute("""SELECT id FROM subjects
            WHERE queue=? AND finding_count=0 AND id NOT IN (SELECT subject FROM leases)
            ORDER BY id LIMIT ?""", (queue, count))]
        db.executemany("INSERT INTO leases VALUES(?,?,?)", [(s, owner, now + ttl) for s in ids])
    return [subject_detail(db, s) for s in ids]


def validate_review(db, review):
    """Structural grounding gate, not an assertion that the analyst is correct."""
    subject = review["id"]
    details = subject_detail(db, subject, internal=True)
    if details["finding_count"]:
        raise ValueError("Subject already has a finding: " + subject)
    if details.get("cohort","frozen")=="subsequent":
        revision=review.get("snapshot_revision")
        if not revision or any(a.get("revision")!=revision for a in review.get("anchors",[])):
            raise ValueError("Missing or mixed subsequent snapshot")
    elif review.get("frozen_revision") != FREEZE:
        raise ValueError("Wrong frozen revision")
    for field in ("analyst_finding", "use_when", "limitations"):
        if not isinstance(review.get(field), str) or len(review[field].strip()) < 20:
            raise ValueError("Missing substantive " + field)
    if review.get("readiness_credit", 0) != 0:
        raise ValueError("Publisher readiness requires a separate artifact audit")
    anchors = review.get("anchors", [])
    if not anchors:
        raise ValueError("No evidence anchors")
    kinds = set()
    for anchor in anchors:
        candidates = [e for e in details["evidence"] if e["revision"] == anchor.get("revision")
                      and e["locator"] == anchor.get("locator") and e["sha256"] == anchor.get("sha256")]
        if len(candidates) != 1:
            raise ValueError("Evidence identity mismatch")
        item = candidates[0]
        value = item["body"]
        for field in anchor.get("field", "").split("."):
            if field:
                value = value[int(field)] if isinstance(value, list) else value[field]
        quote = anchor.get("quote", "")
        complete_config = (details.get("category") in {"reddit_subreddits", "youtube_queries"}
                           and item["kind"] == "reference" and value == item["body"] == quote
                           and subject == details["category"] + ":" + quote)
        if not isinstance(value, str) or not quote.strip() or (len(quote.strip()) < 20 and not complete_config) or quote not in value:
            raise ValueError("Anchor is not an exact source span")
        kinds.add(item["kind"])
    if subject.startswith("yt:") and "transcript_candidate" not in kinds:
        raise ValueError("Metadata/fragment cannot earn video analysis credit")
    if review.get("analysis_credit") != 1:
        raise ValueError("Review must state analysis credit explicitly")
    return True


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--db", type=Path, default=ROOT / "scratch/research.sqlite")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("build")
    commands.add_parser("status")
    p = commands.add_parser("show"); p.add_argument("id")
    p = commands.add_parser("search"); p.add_argument("query"); p.add_argument("--limit", type=int, default=20)
    p = commands.add_parser("claim"); p.add_argument("--queue", required=True); p.add_argument("--count", type=int, default=20)
    p.add_argument("--owner", required=True); p.add_argument("--out", type=Path, required=True)
    p = commands.add_parser("validate"); p.add_argument("file", type=Path)
    p = commands.add_parser("export"); p.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.command == "build":
        print(dump(build(ROOT, args.db)))
        return
    with open_db(args.db) as db:
        if args.command == "status":
            result = {r[0]: json.loads(r[1]) for r in db.execute("SELECT * FROM meta")}
        elif args.command == "show":
            result = subject_detail(db, args.id)
        elif args.command == "search":
            result = [dict(r) for r in db.execute("""SELECT s.id,s.title,s.category,s.queue,s.finding_count,
                snippet(search,2,'[',']','...',24) AS excerpt FROM search
                JOIN subjects s ON s.id=search.id WHERE search MATCH ? ORDER BY rank LIMIT ?""",
                (args.query, args.limit))]
        elif args.command == "claim":
            result = claim(db, args.queue, args.count, args.owner)
            args.out.parent.mkdir(parents=True, exist_ok=True)
            args.out.write_text(dump(result) + "\n", encoding="utf-8")
            result = {"claimed": len(result), "path": str(args.out)}
        elif args.command == "validate":
            rows = rows_of(read(args.file))
            if len({r["id"] for r in rows}) != len(rows):
                raise ValueError("Repeated IDs in review batch")
            for row in rows:
                validate_review(db, row)
            result = {"grounding_gate_passed": len(rows), "semantic_review": "required"}
        elif args.command == "export":
            args.out.mkdir(parents=True, exist_ok=True)
            handles = {}
            try:
                for row in db.execute("SELECT * FROM subjects ORDER BY id"):
                    item = dict(row)
                    item["findings"] = [dict(r) for r in db.execute(
                        "SELECT path,offset FROM findings WHERE subject=?", (row["id"],))]
                    item['evidence']=[{**dict(e),'raw_url':'https://raw.githubusercontent.com/Eitanvinokur12345/AI-YouTube-Playlist-Information-Extractor/'+e['revision']+'/'+quote(e['path'],safe='/')}
                        for e in db.execute('SELECT revision,path,locator,kind,sha256 FROM evidence WHERE subject=?',(row['id'],))]
                    item['publishers']=[json.loads(e[0]) for e in db.execute('SELECT body FROM publisher_matches WHERE subject=?',(row['id'],))]
                    kind = row["category"]
                    if kind not in handles:
                        handles[kind] = (args.out / (kind + ".jsonl")).open("w", encoding="utf-8")
                    handles[kind].write(dump(item) + "\n")
            finally:
                for h in handles.values():
                    h.close()
            result = {"files": len(handles), "subjects": db.execute("SELECT count(*) FROM subjects").fetchone()[0]}
        print(dump(result))


if __name__ == "__main__":
    main()
