"""Recover explicit video references only from matching historical name and description."""
import hashlib,json,re,sqlite3
from collections import defaultdict,Counter
from src.research_core import ROOT,dump

def recover(db,folder):
    wanted=defaultdict(list)
    for sid,sha,body in db.execute("SELECT subject,sha256,body FROM evidence WHERE subject LIKE 'design:%' AND locator LIKE 'designs/%'"):
        v=json.loads(body)
        if not v.get('source_url') and v['look'].strip():
            wanted[v['name'],v['look']].append((sid,sha))
    links=defaultdict(dict)
    files=sorted(p for p in folder.glob('*.json') if re.fullmatch('[a-f0-9]{40}',p.stem))
    for file in files:
        for offset,v in enumerate(json.loads(file.read_bytes())['designs']):
            key=v.get('name'),v.get('look')
            if key not in wanted or len(wanted[key])!=1:continue
            url=v.get('source_url') or ''
            if not re.fullmatch(r'https://www\.youtube\.com/watch\?v=[A-Za-z0-9_-]{11}',url):continue
            sid,sha=wanted[key][0]
            vid='yt:'+url[-11:]
            links[sid].setdefault(vid,dict(url=url,revision=file.stem,offset=offset,
                record_sha256=hashlib.sha256(dump(v).encode()).hexdigest(),subject_sha256=sha,
                catalog_id=vid if db.execute('SELECT 1 FROM subjects WHERE id=?',(vid,)).fetchone() else None))
    return dict(snapshots=len(files),scope='Exact name and description in historical data/designs.json. Video references only. Playback and content not verified.',entries={k:list(v.values()) for k,v in sorted(links.items())})

if __name__=='__main__':
    with sqlite3.connect((ROOT/'scratch/research.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        report=recover(db,ROOT/'scratch/design-snapshots')
    path=ROOT/'data/research_design_sources.json'
    path.with_suffix('.tmp').write_text(dump(report),encoding='utf8')
    path.with_suffix('.tmp').replace(path)
    print(report['snapshots'],Counter(len(v) for v in report['entries'].values()))
