"""Inventory pinned skill files without importing or executing publisher content."""
from pathlib import Path
import sqlite3,hashlib,json,re,collections
from urllib.parse import quote
from concurrent.futures import ThreadPoolExecutor
from src.research_core import ROOT,dump
from src.research_artifacts import verify

def main():
    source=ROOT/'scratch/publisher-audit'
    report=json.loads((source/'report.json').read_bytes())
    catalog=json.loads((ROOT/'data/research_artifacts.json').read_bytes())
    known={(a['raw_url'],a['sha256']):a for a in catalog['artifacts'] if a['retrieval_status']=='hash_verified'}
    db=sqlite3.connect((ROOT/'scratch/research.sqlite').as_uri()+'?mode=ro',uri=True)
    ids={s for s, in db.execute("select id from subjects where category='skill'")}
    rows=[]
    for p in report['packages']:
        repo=p['repository']
        rev=p['revision']
        for f in p.get('files',[]):
            path=Path(f['path'])
            if path.name!='SKILL.md':continue
            raw=(source/f['cache_file']).read_bytes()
            sha=hashlib.sha256(raw).hexdigest()
            if sha!=f['sha256']:raise ValueError('Archive hash mismatch')
            text=raw.decode('utf-8-sig',errors='replace')
            header=text.split('---',2)
            name=re.search(r'^name:\s*([^\r\n]+)',header[1],re.M) if len(header)==3 and not header[0].strip() else None
            key=name.group(1).strip().strip(chr(34)+chr(39)) if name else path.parent.name
            url='https://raw.githubusercontent.com/'+repo+'/'+rev+'/'+quote(f['path'],safe='/')
            candidate='skill:'+key
            subjects=[]
            reason='no_matching_id'
            if candidate in ids:
                reason='name_only'
                for body, in db.execute("SELECT body FROM evidence WHERE subject=? AND locator NOT LIKE 'elements_index%'",(candidate,)):
                    data=json.loads(body)
                    if not isinstance(data,dict):continue
                    if str(data.get('github') or '').rstrip('/').lower()=='https://github.com/'+repo.lower() and name:
                        reason='declared_repository_and_name'
                        subjects=[candidate]
                    desc=' '.join(str(data.get('description') or '').split())
                    if len(desc)>=100 and desc in ' '.join(text.split()) and name:
                        reason='exact_description_and_name'
                        subjects=[candidate]
            rows.append(dict(repository=repo,revision=rev,path=f['path'],sha256=sha,raw_url=url,
                id=hashlib.sha256((url+'\n'+sha).encode()).hexdigest(),artifact_type='skill',skill_name=key,
                subjects=subjects,candidate_id=candidate if candidate in ids else None,match_basis=reason,
                findings=[],package_sha256=p['archive_sha256'],has_name=bool(name),
                sections=[s[:100] for s in re.findall(r'^## ([^\n]+)',text,re.M)][:15]))
    def check(row):
        prior=known.get((row['raw_url'],row['sha256']))
        if prior:return dict(row,retrieval_status='hash_verified',bytes=prior['bytes'],actual_sha256=row['sha256'])
        return verify(row,source/'objects')
    print(len(rows),collections.Counter(r['match_basis'] for r in rows),flush=True)
    results=[]
    with ThreadPoolExecutor(4) as pool:
        for row in pool.map(check,rows):
            results.append(row)
            if len(results)%50==0:print(len(results),flush=True)
    target=ROOT/'data/research_skills.json'
    target.write_text(dump(dict(artifacts=results,scope='Package inventory. Exact source matches do not imply runtime testing. Name-only candidates are not linked.')),encoding='utf8')
    print(collections.Counter(r['retrieval_status'] for r in results))
if __name__=='__main__':main()
