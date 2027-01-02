"""Read-only archive navigation for humans and JSON tools."""
import argparse, hashlib, json, re, sqlite3
if __package__:
    from .prompt_cards import classify, SECRET
else:
    from prompt_cards import classify, SECRET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def lookup(db, query, category=None, limit=10):
    db.row_factory = sqlite3.Row
    if query.startswith("quarantine/"):
        return [dict(r) for r in db.execute("""
            SELECT subject,json_extract(body,'$.classification') AS classification,
                   json_extract(body,'$.analyst_finding') AS assessment
            FROM findings WHERE json_extract(body,'$.kind')='archived_command_review'
            AND json_extract(body,'$.classification')=? ORDER BY subject LIMIT ?
        """,(query.split("/",1)[1],limit))]
    if query.startswith("group/"):
        return [dict(r) for r in db.execute("""
            SELECT subject,json_extract(body,'$.video_id') AS video_id
            FROM findings WHERE json_extract(body,'$.content_group')=? ORDER BY subject
        """,(query[6:],))]
    if query.startswith("publisher/"):
        terms=query[len("publisher/"):].casefold().split()
        unique={}
        for catalog in ("artifacts","skills"):
            for a in json.loads((ROOT/f"data/research_{catalog}.json").read_bytes())["artifacts"]:
                key=a["raw_url"],a["sha256"]
                prior=unique.get(key,{})
                unique[key]={**prior,**a,"subjects":sorted(set(prior.get("subjects",[])+a["subjects"]))}
        skills=unique.values()
        return [a for a in skills if all(t in (a["repository"]+" "+a["path"]+" "+a.get("skill_name","")).casefold() for t in terms)][:limit]
    if query.startswith(("design:", "design+")):
        designs=json.loads((ROOT/"docs/research/design-evidence.json").read_bytes())["entries"]
        if query.startswith("design+"):
            terms=set(query.lower().split("+")[1:])
            return [dict(id=sid, source_kind=v["source_kind"], evidence={key:v["description"][slice(*v["mentions"][key])] for key in sorted(terms)})
                    for sid,v in designs.items() if terms <= v["mentions"].keys()][:limit]
    item = db.execute("SELECT * FROM subjects WHERE id=?", (query,)).fetchone()
    if not item and query.startswith(("https://","http://")):
        return [dict(r) for r in db.execute("""
            SELECT DISTINCT l.subject,s.title,l.relation,l.locator FROM source_links l
            JOIN subjects s ON s.id=l.subject WHERE l.target=? ORDER BY l.subject,l.relation,l.locator
        """, (query,))]
    if item:
        result = dict(item)
        if query.startswith("design:") and query in designs:
            result["description_evidence"]=designs[query]
        for table in ("evidence", "findings", "publisher_matches"):
            rows = []
            for row in db.execute(f"SELECT * FROM {table} WHERE subject=?", (query,)):
                obj = dict(row)
                body = obj.pop("body")
                if table == "evidence" and hashlib.sha256(body.encode()).hexdigest() != obj["sha256"]:
                    raise ValueError("Stored evidence hash mismatch")
                obj["content"] = json.loads(body)
                rows.append(obj)
            result[table] = rows
        def data(name):
            return json.loads((ROOT / "data" / f"research_{name}.json").read_text(encoding="utf-8-sig"))
        if query.startswith("arxiv:"):
            result["paper"]=data("papers")["entries"].get(query)
        screen_path=ROOT/"backlog-research/security/archive-screen.json"
        if screen_path.exists():
            report_bytes=screen_path.read_bytes()
            receipt=data("archive_receipt")
            if hashlib.sha256(report_bytes).hexdigest()!=receipt["report_sha256"]:
                raise ValueError("Screening report mismatch")
            report=json.loads(report_bytes)
            result["stored_text_indicators"]=[h for h in report["hits"] if h["id"]==query
                and any(e["sha256"]==h["sha256"] and e["locator"]==h["locator"] for e in result["evidence"])]
            triage=data("triage")
            if result["stored_text_indicators"] and triage["report_sha256"]==receipt["report_sha256"]:
                result["indicator_context"]=triage["subjects"].get(query)
            result["indicator_scope"]=report["scope"]
        scan = data("security")
        hashes = set(scan["source_artifact_hashes"]) if scan["result"] == "no_detection" and scan["exit_code"] == 0 else set()
        skill_scan=data("skill_scan")
        if skill_scan["result"]=="no_detection" and skill_scan["exit_code"]==0:
            hashes.update(skill_scan["source_artifact_hashes"])
        sources={}
        for a in data("artifacts")["artifacts"]+data("skills")["artifacts"]:
            if query in a["subjects"]:
                sources[a["raw_url"],a["sha256"]]=dict(a,defender_no_detection=a["sha256"] in hashes)
        result["sources"]=list(sources.values())
        result["examples"] = [e for e in data("examples")["examples"] if e["subject_id"] == query]
        for key,table,column in (("outgoing","routes","subject"),("incoming","routes","target"),
                                 ("missing","unresolved_routes","subject"),("unverified_links","source_links","subject")):
            result[key] = [dict(r) for r in db.execute(f"SELECT * FROM {table} WHERE {column}=?", (query,))]
        if query.startswith("prompt:"):
            for e in result["evidence"]:
                if e["locator"].startswith("prompts/prompts/"):
                    result["prompt_status"]=classify(query,e["content"])
        if (result.get("prompt_status") in ("withheld_instruction","withheld_secret","review_required")
                or any(SECRET.search(str(e["content"])) for e in result["evidence"])
                or any(r["content"].get("classification")=="possible_embedded_secret" for r in result["findings"])):
            for e in result["evidence"]:
                e["content"]={"withheld":result.get("prompt_status","possible_embedded_secret")}
        return result
    terms = re.findall(r"[^\W_]+", query)
    if not terms:
        return []
    match = " AND ".join('"' + term + '"*' for term in terms)
    return [dict(r) for r in db.execute("""
        SELECT s.id,s.title,s.category,s.queue,s.cohort,s.finding_count
        FROM search JOIN subjects s ON search.id=s.id
        WHERE search MATCH ? AND (? IS NULL OR s.category=?)
        ORDER BY bm25(search,0,8,1),s.id LIMIT ?""", (match, category, category, limit))]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("query", help="Keywords or exact category:id")
    parser.add_argument("--category")
    parser.add_argument("--limit", type=int, default=10)
    args = parser.parse_args()
    with sqlite3.connect((ROOT / "scratch/research.sqlite").as_uri()+"?mode=ro", uri=True) as db:
        print(json.dumps(lookup(db, args.query, args.category, max(1,min(100,args.limit)))))
