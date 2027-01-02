"""Expose and reverify every exact artifact buried in the research ledger."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re
from urllib.parse import urlsplit

from src.research_core import ROOT, dump, rows_of, read
from src.source_audit import get


def exact_artifacts(value):
    if isinstance(value, dict):
        sha=value.get('sha256')
        if isinstance(sha,str) and re.fullmatch('[0-9a-f]{64}',sha):
            for field in ('direct_url','raw_url','raw'):
                url=value.get(field)
                if not isinstance(url,str): continue
                parts=urlsplit(url).path.strip('/').split('/')
                if urlsplit(url).hostname=='raw.githubusercontent.com' and len(parts)>=4 and re.fullmatch('[0-9a-f]{40}',parts[2]):
                    yield {'raw_url':url,'sha256':sha,'revision':parts[2],'repository':'/'.join(parts[:2]),
                           'path':'/'.join(parts[3:]),'artifact_type':value.get('type', 'skill' if url.endswith('/SKILL.md') else 'source_file')}
        for item in value.values(): yield from exact_artifacts(item)
    elif isinstance(value,list):
        for item in value: yield from exact_artifacts(item)


def collect(root):
    result={}
    def add(artifact,subject,provenance):
        key=hashlib.sha256((artifact['raw_url']+'\n'+artifact['sha256']).encode()).hexdigest()
        entry=result.setdefault(key,{**artifact,'id':key,'subjects':[],'findings':[],'retrieval_status':'unverified'})
        if subject not in entry['subjects']: entry['subjects'].append(subject)
        if provenance not in entry['findings']: entry['findings'].append(provenance)
    originals=read(root/'data/original_sources.json')
    reverse={}
    for subject,publisher in originals.get('matches',{}).items(): reverse.setdefault(publisher,[]).append(subject)
    for i,entry in enumerate(originals['entries']):
        for artifact in exact_artifacts(entry):
            for subject in reverse.get(entry['id'],[entry['id']]):
                add(artifact,subject,f'data/original_sources.json#/entries/{i}')
    for subject,entry in read(root/'docs/source-ready.json').items():
        for artifact in exact_artifacts(entry): add(artifact,subject,'docs/source-ready.json#'+subject)
    for p in sorted((root/'backlog-research/batches').glob('*.json')):
        for i,row in enumerate(rows_of(read(p))):
            subject=row.get('id') or row.get('stable_id')
            if not subject: continue
            for artifact in exact_artifacts(row):
                add(artifact,subject,p.relative_to(root).as_posix()+'#/'+str(i))
    correction_file=root/'backlog-research/artifact-corrections.json'
    if correction_file.exists():
        for correction in read(correction_file):
            entry=result.get(correction['artifact_id'])
            if not entry or entry['raw_url']!=correction['old_url'] or entry['sha256']!=correction['old_sha256']:
                raise ValueError('Correction does not match the original artifact')
            entry['historical_raw_url']=entry['raw_url'];entry['historical_sha256']=entry['sha256']
            entry['raw_url']=correction['corrected_url'];entry['sha256']=correction['actual_sha256']
            entry['path']='/'.join(urlsplit(entry['raw_url']).path.strip('/').split('/')[3:])
            entry['correction']='backlog-research/artifact-corrections.json'
    return sorted(result.values(),key=lambda e:(e['repository'],e['path'],e['revision']))


def verify(entry,cache):
    out=dict(entry)
    try:
        raw=get(entry['raw_url'],8*1024*1024)
        actual=hashlib.sha256(raw).hexdigest()
        out.update(actual_sha256=actual,bytes=len(raw),retrieval_status='hash_verified' if actual==entry['sha256'] else 'hash_mismatch')
        suffix=Path(entry['path']).suffix
        if not re.fullmatch(r'\.[A-Za-z0-9]{1,10}',suffix): suffix='.bin'
        path=cache/(actual+suffix);path.write_bytes(raw)
    except Exception as ex:
        out.update(retrieval_status='retrieval_failed',error=type(ex).__name__)
    return out


def main():
    artifacts=collect(ROOT)
    cache=ROOT/'scratch/publisher-audit/objects';cache.mkdir(parents=True,exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as pool:
        results=[]
        for i,result in enumerate(pool.map(lambda e:verify(e,cache),artifacts),1):
            results.append(result)
            if i%50==0: print(dump({'checked':i,'total':len(artifacts)}),flush=True)
    catalog={'schema_version':1,'checked_at':datetime.now(timezone.utc).isoformat(),'artifacts':results,
             'note':'Direct bytes and hashes are verified separately from publisher identity, package safety and runtime compatibility. Findings retain their original review scope.'}
    target=ROOT/'data/research_artifacts.json'
    target.write_text(json.dumps(catalog,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(dump({'artifacts':len(results),'verified':sum(e['retrieval_status']=='hash_verified' for e in results),
                'subjects':len({s for e in results for s in e['subjects']})}))


if __name__=='__main__':main()
