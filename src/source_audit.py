"""Retrieve pinned publisher bytes and inspect packages without executing them."""
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
import io
import json
from pathlib import Path, PurePosixPath
import re
import tarfile
import time
from urllib.error import HTTPError
from urllib.parse import urlsplit
from urllib.request import Request, urlopen

from src.research_core import ROOT, dump

MAX_ARCHIVE = 80 * 1024 * 1024
MAX_EXPANDED = 400 * 1024 * 1024
INDICATORS = {
    'remote_shell_pipeline':r'(?:curl|wget)[^\n]{0,250}\|\s*(?:bash|sh|zsh|powershell)',
    'recursive_delete':r'\brm\s+-[rfRF]{1,4}\b|shutil\.rmtree|Remove-Item[^\n]*-Recurse',
    'dynamic_execution':r'\beval\s*\(|\bexec\s*\(|Invoke-Expression|\bIEX\b',
    'process_execution':r'subprocess\.|child_process|os\.system\s*\(|Start-Process',
    'credential_access':r'os\.environ|process\.env|\.ssh[/\\]|\.aws[/\\]|keyring|credential',
    'outbound_network':r'\bfetch\s*\(|requests\.(?:post|get)|urllib\.request|https?://',
}


def get(url, limit):
    if urlsplit(url).hostname not in {'raw.githubusercontent.com','codeload.github.com'}:
        raise ValueError('Only pinned GitHub content is supported')
    for attempt in range(3):
        try:
            req=Request(url,headers={'User-Agent':'Excavatortron-Source-Audit/1.0'})
            with urlopen(req,timeout=40) as response:
                if urlsplit(response.url).hostname not in {'raw.githubusercontent.com','codeload.github.com'}:
                    raise ValueError('Unexpected redirect host')
                data=response.read(limit+1)
            if len(data)>limit: raise ValueError('Download exceeds documented size cap')
            return data
        except HTTPError as ex:
            if ex.code not in (429,500,502,503,504) or attempt==2: raise
            time.sleep(min(30,max(2**attempt,int(ex.headers.get('Retry-After','0')) if ex.headers.get('Retry-After','').isdigit() else 0)))


def raw_identity(entry):
    p=urlsplit(entry['raw_url'])
    bits=p.path.strip('/').split('/')
    if p.hostname!='raw.githubusercontent.com' or len(bits)<4 or not re.fullmatch('[0-9a-f]{40}',bits[2]):
        raise ValueError('Source URL must pin a full Git commit')
    if entry.get('revision')!=bits[2]: raise ValueError('Revision mismatch')
    return '/'.join(bits[:2]),bits[2],'/'.join(bits[3:])


def inspect_package(key, cache):
    repo,revision=key
    destination=cache/('package-'+hashlib.sha256((repo+'@'+revision).encode()).hexdigest()[:20])
    destination.mkdir(parents=True,exist_ok=True)
    archive=destination/'source.tar.gz'
    raw=archive.read_bytes() if archive.exists() else get(f'https://codeload.github.com/{repo}/tar.gz/{revision}',MAX_ARCHIVE)
    if not archive.exists(): archive.write_bytes(raw)
    files=[];skipped=[];total=0
    with tarfile.open(fileobj=io.BytesIO(raw),mode='r:gz') as tar:
        for member in tar:
            parts=PurePosixPath(member.name).parts
            if not parts: continue
            relative=PurePosixPath(*parts[1:])
            if member.isdir(): continue
            if not member.isfile() or member.name.startswith('/') or '..' in parts or '\\' in member.name or ':' in member.name:
                skipped.append({'path':str(relative),'reason':'nonregular_or_unsafe_archive_path'});continue
            if member.size>8*1024*1024 or total+member.size>MAX_EXPANDED:
                skipped.append({'path':str(relative),'reason':'size_cap'});continue
            data=tar.extractfile(member).read();total+=len(data)
            file_hash=hashlib.sha256(data).hexdigest()
            suffix=relative.suffix if re.fullmatch(r'\.[A-Za-z0-9]{1,10}',relative.suffix) else '.bin'
            path=cache/'objects'/(file_hash+suffix)
            path.parent.mkdir(parents=True,exist_ok=True);path.write_bytes(data)
            hits=[]
            try:
                text=data.decode('utf-8')
                if '\x00' in text: raise UnicodeError()
                for kind,pattern in INDICATORS.items():
                    found=list(re.finditer(pattern,text,re.I))
                    if found: hits.append({'kind':kind,'count':len(found),'lines':[text.count('\n',0,m.start())+1 for m in found[:12]]})
                text_scan='complete'
            except UnicodeError: text_scan='binary_not_text_scanned'
            files.append({'path':str(relative),'sha256':file_hash,'bytes':len(data),'cache_file':str(path.relative_to(cache)), 'text_scan':text_scan,'indicators':hits})
    return {'repository':repo,'revision':revision,'archive_url':f'https://codeload.github.com/{repo}/tar.gz/{revision}',
            'archive_sha256':hashlib.sha256(raw).hexdigest(),'files':files,'skipped':skipped,
            'scope':'Tracked repository files at this revision; dependencies, LFS targets and submodules are not fetched; no code executed.',
            'antivirus':'pending','local_cache':str(destination)}


def run():
    catalog=json.loads((ROOT/'docs/source-ready.json').read_text(encoding='utf-8'))
    cache=ROOT/'scratch/publisher-audit';cache.mkdir(parents=True,exist_ok=True)
    groups={};results={};errors=[]
    for identifier,entry in catalog.items():
        try:
            repo,revision,path=raw_identity(entry)
            groups.setdefault((repo,revision),[]).append((identifier,entry,path))
        except (ValueError,KeyError) as ex: errors.append({'id':identifier,'error':str(ex)})
    def task(item):
        key,entries=item
        try:
            try:
                audit=inspect_package(key,cache)
            except Exception as ex:
                audit={'error':type(ex).__name__,'reason':str(ex)[:300],'repository':key[0],'revision':key[1],'files':[]}
            manifests={f['path']:f for f in audit['files']}
            items=[]
            for identifier,entry,path in entries:
                try:
                    raw=get(entry['raw_url'],4*1024*1024)
                    actual=hashlib.sha256(raw).hexdigest()
                    matched=actual==entry['sha256']
                    package_match=path in manifests and manifests[path]['sha256']==actual
                    raw_path=cache/'objects'/(actual+'.txt')
                    raw_path.parent.mkdir(parents=True,exist_ok=True);raw_path.write_bytes(raw)
                    items.append({'id':identifier,'raw_url':entry['raw_url'],'sha256':actual,
                        'expected_sha256':entry['sha256'],'hash_verified':matched,'package_file_verified':package_match,
                        'revision':key[1],'package_url':entry['package_url'],'source_path':path})
                except Exception as ex: items.append({'id':identifier,'error':type(ex).__name__})
            return key,audit,items
        except Exception as ex:
            return key,{'error':type(ex).__name__,'repository':key[0],'revision':key[1]},[]
    packages=[]
    with ThreadPoolExecutor(max_workers=4) as pool:
        for key,audit,items in pool.map(task,groups.items()):
            packages.append(audit)
            for item in items: results[item['id']]=item
            print(dump({'repository':key[0],'files':len(audit.get('files',[])),'error':audit.get('error'),'entries':len(items)}),flush=True)
    report={'checked_at':datetime.now(timezone.utc).isoformat(),'catalog_entries':len(catalog),
        'entries':results,'packages':packages,'errors':errors,'readiness_credit':0,
        'note':'Hash matching confirms byte identity, not safety. Pattern hits require contextual review; absence of hits is not malware clearance.'}
    (cache/'report.json').write_text(json.dumps(report,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    print(dump({'entries':len(results),'hash_verified':sum(x.get('hash_verified',False) for x in results.values()),'packages':len(packages)}))


if __name__=='__main__': run()
