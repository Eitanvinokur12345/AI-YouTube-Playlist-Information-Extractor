"""Resolve the existing arXiv inventory, without adding new research subjects."""
import hashlib,json,re,sqlite3,time,urllib.request,xml.etree.ElementTree as ET
from pathlib import Path
from collections import Counter
from src.research_core import ROOT,dump

def parse(raw,requested):
    root=ET.fromstring(raw)
    records={}
    for entry in root.findall('{*}entry'):
        url=entry.findtext('{*}id','')
        m=re.fullmatch(r'https?://arxiv\.org/abs/(\d{4}\.\d{4,5})v(\d+)',url)
        if not m or m[1] not in requested:raise ValueError('Unexpected identifier '+url)
        aid,version=m.groups()
        title=' '.join(entry.findtext('{*}title','').split())
        abstract=' '.join(entry.findtext('{*}summary','').split())
        if not title or not abstract or aid in records:raise ValueError('Incomplete or duplicate metadata')
        records[aid]=dict(title=title,version=int(version),url='https://arxiv.org/abs/'+aid+'v'+version,
            pdf='https://arxiv.org/pdf/'+aid+'v'+version,published=entry.findtext('{*}published'),
            updated=entry.findtext('{*}updated'),categories=[e.get('term') for e in entry.findall('{*}category')],
            authors=[e.findtext('{*}name') for e in entry.findall('{*}author')],
            abstract_sha256=hashlib.sha256(abstract.encode()).hexdigest(),abstract=abstract)
    return records

def main():
    folder=ROOT/'scratch/arxiv'
    folder.mkdir(exist_ok=True)
    with sqlite3.connect((ROOT/'scratch/research.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        ids=[s[6:] for s, in db.execute("SELECT id FROM subjects WHERE category='arxiv' ORDER BY id")]
    assert all(re.fullmatch(r'\d{4}\.\d{4,5}',s) for s in ids)
    rows={}
    last=0
    for i in range(0,len(ids),50):
        batch=ids[i:i+50]
        url='https://export.arxiv.org/api/query?id_list='+','.join(batch)+'&max_results='+str(len(batch))
        path=folder/(hashlib.sha256(url.encode()).hexdigest()+'.xml')
        try:
            if path.exists():raw=path.read_bytes()
            else:
                time.sleep(max(0,3.2-(time.monotonic()-last)))
                last=time.monotonic()
                req=urllib.request.Request(url,headers={'User-Agent':'ExcavatortronArchive/1.0 (research archive metadata)'})
                with urllib.request.urlopen(req,timeout=35) as response:raw=response.read(5000000)
            entries=parse(raw,batch)
            if not path.exists():path.write_bytes(raw)
            for aid,v in entries.items():
                v['response_sha256']=hashlib.sha256(raw).hexdigest()
                rows['arxiv:'+aid]=v
            print(i,len(entries),flush=True)
        except Exception as e:
            print(i,str(e)[:160],flush=True)
            if getattr(e,'code',None)==429:break
    (folder/'records.json').write_text(dump(rows),encoding='utf8')
    for v in rows.values():v.pop('abstract')
    report=dict(scope='arXiv Atom metadata only. PDF links derived from versioned IDs. No independent validation of paper claims.',entries=rows,
                unresolved=['arxiv:'+k for k in ids if 'arxiv:'+k not in rows])
    (ROOT/'data/research_papers.json').write_text(dump(report),encoding='utf8')
    print(len(ids),len(rows),len(report['unresolved']))
def index_papers(db,root):
    path=root/'data/research_papers.json'
    if not path.exists():return
    papers=json.loads(path.read_bytes())['entries']
    indexes={sid:rowid for rowid,sid in db.execute("SELECT rowid,id FROM search WHERE id LIKE 'arxiv:%'")}
    for sid,record in papers.items():
        if sid not in indexes:continue
        if record['url']!='https://arxiv.org/abs/'+sid[6:]+'v'+str(record['version']):
            raise ValueError('Unexpected paper URL')
        db.execute("UPDATE subjects SET title=? WHERE id=?",(record['title'],sid))
        db.execute("UPDATE search SET title=?,text=? WHERE rowid=?",
                   (record['title'],' '.join(record['authors']+record['categories']+[sid]),indexes[sid]))

if __name__=='__main__':main()
