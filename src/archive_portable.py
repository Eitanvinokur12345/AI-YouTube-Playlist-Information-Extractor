"""Produce an offline, single-file catalog from the verified published partitions."""
import argparse
import base64
import gzip
import hashlib
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
DOCS=ROOT/'docs'
PUBLIC_DATA=('artifacts','examples','security','triage','skills','skill_scan')
EXAMPLES=('roas','sailing','source-card','subscriptions')


def build(target):
    manifest=json.loads((DOCS/'research/manifest.json').read_bytes())
    payload={}
    for item in [*manifest['categories'],manifest['design_evidence']]:
        path=DOCS/'research'/item['path']
        if path.resolve().parent!=(DOCS/'research').resolve():
            raise ValueError('Invalid partition')
        raw=path.read_bytes()
        if hashlib.sha256(raw).hexdigest()!=item['sha256']:
            raise ValueError('Changed partition: '+item['path'])
        payload['research/'+item['path']]=raw
    for name in PUBLIC_DATA:
        key='data/research_'+name+'.json'
        payload['../'+key]=(ROOT/key).read_bytes()
    payload['research/manifest.json']=(DOCS/'research/manifest.json').read_bytes()
    packed={key:base64.b64encode(gzip.compress(raw,compresslevel=5,mtime=0)).decode('ascii')
            for key,raw in payload.items()}
    examples={'examples/'+name+'.html':base64.b64encode((DOCS/'examples'/(name+'.html')).read_bytes()).decode('ascii')
              for name in EXAMPLES}
    revision=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip()
    repo='https://github.com/Eitanvinokur12345/AI-YouTube-Playlist-Information-Extractor/blob/'+revision+'/'
    page=(DOCS/'research.html').read_text(encoding='utf8')
    page=page.replace('<link rel="stylesheet" href="research.css">','<style>'+(DOCS/'research.css').read_text(encoding='utf8')+'</style>')
    page=page.replace('href="index.html"','href="#top"').replace('href="../backlog-research/CORE.md"','href="'+repo+'backlog-research/CORE.md"')
    page=page.replace('href="research/manifest.json"','download="manifest.json" id="download-index"')
    loader=('const archiveFiles='+json.dumps(packed)+', archiveExamples='+json.dumps(examples)+
            ', repositoryBase='+json.dumps(repo)+';')
    loader+="""
const bytes=s=>Uint8Array.from(atob(s),x=>x.charCodeAt(0));
const offlineRead=async key=>{
 if(!Object.hasOwn(archiveFiles,key))throw Error('Unknown catalog file');
 const stream=new Blob([bytes(archiveFiles[key])]).stream().pipeThrough(new DecompressionStream('gzip'));
 return new Response(stream);
};
const outputs=new Map(Object.entries(archiveExamples).map(([k,v])=>[k,URL.createObjectURL(new Blob([bytes(v)],{type:'text/html;charset=utf-8'}))]));
offlineRead('research/manifest.json').then(r=>r.blob()).then(b=>document.getElementById('download-index').href=URL.createObjectURL(b));
"""
    code=(DOCS/'research.js').read_text(encoding='utf8')
    code=code.replace('await fetch(', 'await offlineRead(')
    code=code.replace('const parsed=new URL(url,location.href);',"""if(outputs.has(url)){a.href=outputs.get(url);a.target='_blank';a.rel='noopener';return a;}
 if(url.startsWith('../'))url=repositoryBase+url.slice(3);
 const parsed=new URL(url,location.href);""")
    code=code.replace("$('preview').src=e.output_url","$('preview').srcdoc=new TextDecoder().decode(bytes(archiveExamples[e.output_url]))")
    code=code.replace("history.replaceState(null,'',location.pathname+location.search)","history.replaceState(null,'',location.href.split('#')[0])")
    marker='<script src="research.js" defer></script>'
    if marker not in page or 'fetch(' in code or "srcdoc=" not in code:
        raise ValueError('Viewer contract changed')
    page=page.replace(marker,'<script>'+loader+code+'</script>')
    target.parent.mkdir(parents=True,exist_ok=True)
    temp=target.with_suffix('.building.html')
    temp.write_text(page,encoding='utf8')
    temp.replace(target)
    print(target,target.stat().st_size)

if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('destination',type=Path)
    build(parser.parse_args().destination)
