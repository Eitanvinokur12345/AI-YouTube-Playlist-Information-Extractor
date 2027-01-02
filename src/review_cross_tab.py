"""Audit historical tab removals against catalog IDs and source provenance."""
from collections import defaultdict,Counter
import json,re
from src.research_core import ROOT,FREEZE,open_db,dump,digest,validate_review

def audit(db):
    records=defaultdict(list)
    names=defaultdict(set)
    live={}
    def norm(v):return re.sub(r'[^a-z0-9]+','',v.casefold())
    for sid,body,sha in db.execute("""SELECT subject,body,sha256 FROM evidence
            WHERE (subject LIKE 'skill:%' AND locator LIKE 'skills/skills/%')
               OR (subject LIKE 'tool:%' AND locator LIKE 'tools/tools/%')"""):
        v=json.loads(body)
        title=v.get('skill_name') or v.get('name') or ''
        if norm(title):names[norm(title)].add(sid)
        live[sid]=(v,sha,title)
    for e in db.execute("""SELECT e.*,s.cohort FROM evidence e JOIN subjects s ON e.subject=s.id
                           WHERE locator LIKE '_removed_cross_tab/%' ORDER BY subject,locator"""):
        records[e['subject']].append(e)
    out=defaultdict(list)
    for sid,refs in records.items():
        e=refs[0]
        if len({r['sha256'] for r in refs})!=1:raise ValueError(sid)
        v=json.loads(e['body'])
        prefix={'skills':'skill:','tools':'tool:'}[v['tab']]
        opposite='tool:' if prefix=='skill:' else 'skill:'
        url=v['source_url']
        exact=opposite+v['slug']
        same=prefix+v['slug']
        label=norm(v['name'])
        candidates=sorted(({same,exact}&live.keys())|names[label])
        matches=[]
        for dest in candidates:
            row,sha,title=live[dest]
            fields=[key for key in ('source_url','also_seen_in','github','homepage')
                    if url==row.get(key) or isinstance(row.get(key),list) and url in row[key]]
            matches.append(dict(id=dest,sha256=sha,matched_name=norm(title)==label,
                         matched_slug=dest in (same,exact),source_fields=fields))
        matched=[m['id'] for m in matches if m['source_fields']]
        opposite_hits=[m['id'] for m in matches if m['id'].startswith(opposite)]
        if matched:status='source_retained'
        elif opposite_hits:status='alternate_tab_candidate'
        elif candidates:status='same_tab_only'
        else:status='unresolved'
        vid=re.fullmatch(r'https://www.youtube.com/watch\?v=([\w-]{11})',url)
        video='yt:'+vid[1] if vid and db.execute('SELECT 1 FROM subjects WHERE id=?',('yt:'+vid[1],)).fetchone() else None
        target=', '.join(opposite_hits) or 'none'
        source=', '.join(matched) or 'none'
        note=f"Removed from {v['tab']} as {v['slug']}. The ledger contains {len(refs)} identical occurrence(s). Other-tab candidates by slug or normalized name: {target}. Candidates retaining the exact URL: {source}."
        if v.get('reason'):note+=' Recorded reason: '+v['reason']
        if same in candidates:note+=f' The same-tab ID {same} is also present in the inventory.'
        use={'source_retained':'Follow the matched source fields to compare the retained record with the removal receipt. Shared directories can cite multiple products.',
             'alternate_tab_candidate':'Compare the candidate with the archived source before assigning the old reference. Name or slug agreement alone cannot prove continuity.',
             'same_tab_only':'Inspect the surviving same-tab record for reintroduction or name reuse. The removal log cannot establish when it returned.',
             'unresolved':'Recover the original record from historical snapshots before restoring a link. No matching active name or slug was found.'}[status]
        anchors=[dict(revision=r['revision'],locator=r['locator'],sha256=r['sha256'],field='source_url',quote=url) for r in refs]
        review=dict(id=sid,kind='cross_tab_provenance_audit',title=v['name'],anchors=anchors,
            analyst_finding=note,use_when=use,limitations='The removal receipt does not include the original full record. Exact URL equality cannot prove retained functionality, publisher identity or safety.',
            review_scope='Removal metadata only. No source content or video credit.',analysis_credit=1,readiness_credit=0,
            retention=status,candidates=matches,video_id=video)
        if e['cohort']=='frozen':review['frozen_revision']=FREEZE
        else:review['snapshot_revision']=e['revision']
        out[e['cohort']].append(review)
    return out

if __name__=='__main__':
    with open_db(ROOT/'scratch/research.sqlite') as db:
        for cohort,rows in audit(db).items():
            print(cohort,len(rows),Counter(x['retention'] for x in rows),sum(bool(x['video_id']) for x in rows))
            (ROOT/'scratch'/('cross-'+cohort+'.json')).write_text(json.dumps(rows,indent=2,ensure_ascii=False)+'\n',encoding='utf8')
