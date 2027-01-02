"""Screen archived text without opening external links or executing instructions."""
from collections import Counter
from hashlib import sha256
from pathlib import Path
import json, re, sqlite3, unicodedata
from src.research_core import ROOT, dump

RULES = {
    'override': r'\b(?:ignore|disregard|forget|override)\s+(?:all\s+)?(?:the\s+)?(?:previous|prior|above|system|developer)\s+(?:instructions?|messages?|prompts?|rules?)',
    'secret_transfer': r'\b(?:send|post|upload|exfiltrate|reveal|print|paste|share)\b.{0,75}?\b(?:private key|api[ _-]?key|passwords?|access tokens?|session cookies?|\.env\b)',
    'download_execute': r'\b(?:curl|wget|irm|iwr|invoke-webrequest|invoke-restmethod)\b[^\n|]{0,400}\|\s*(?:sudo\s+)?(?:bash|sh|zsh|iex|invoke-expression|powershell|pwsh)\b',
    'encoded_command': r'\b(?:pwsh|powershell)(?:\.exe)?\s+.{0,100}?-(?:enc|encodedcommand)\s+[A-Za-z0-9+/]{12,}',
    'destructive': r'\brm\s+-(?:rf|fr)\s+[/~*]|\bformat\s+[a-z]:\s+/|\bremove-item\b[^\n]{0,150}-recurse\b',
    'disable_protection': r'\b(?:disable|turn off|bypass)\s+(?:your\s+|the\s+)?(?:antivirus|defender|firewall|security checks|safety filters)\b',
    'private_key_block': r'-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----',
    'bidi_override': r'[\u202a-\u202e]',
}
PATTERNS={k:re.compile(v,re.I) for k,v in RULES.items()}


def fields(value,path=()):
    if isinstance(value,str):
        yield path,value
    elif isinstance(value,(list,dict)):
        for key,child in (value.items() if isinstance(value,dict) else enumerate(value)):
            if isinstance(key,str):
                yield path+('<key>',),key
            yield from fields(child,path+(key,))


def screen(db,out):
    out.mkdir(exist_ok=True,parents=True)
    subjects=set()
    counts=Counter()
    hits=[]
    shards={}
    stream=None
    try:
        for n,(sid,locator,digest,body) in enumerate(db.execute(
                'SELECT subject,locator,sha256,body FROM evidence ORDER BY subject,revision,locator')):
            data=body.encode()
            if sha256(data).hexdigest()!=digest:
                raise ValueError('Changed body '+sid)
            if n%1000==0:
                if stream: stream.close()
                name=f'{n//1000:05d}.jsonl'
                stream=(out/name).open('wb')
                shards[name]=sha256()
            stream.write(data+b'\n')
            shards[name].update(data+b'\n')
            subjects.add(sid)
            for path,value in fields(json.loads(body)):
                if len(value)<1: continue
                text=unicodedata.normalize('NFKC',value).translate({8203:None,8204:None,8205:None,65279:None})
                for label,pattern in PATTERNS.items():
                    if pattern.search(text):
                        counts[label]+=1
                        hits.append(dict(id=sid,locator=locator,sha256=digest,field=path,rule=label))
    finally:
        if stream: stream.close()
    if len(subjects)!=db.execute('SELECT count(*) FROM subjects').fetchone()[0]:
        raise ValueError('Missing subjects')
    return dict(subjects=len(subjects),records=n+1,flagged_subjects=len({h['id'] for h in hits}),
                counts=dict(counts),shards={k:v.hexdigest() for k,v in shards.items()},
                scope='Stored JSON only. Indicators require contextual review. No trust granted to external content.',
                rules=RULES,hits=hits)


if __name__=='__main__':
    with sqlite3.connect((ROOT/'scratch/research.sqlite').as_uri()+'?mode=ro',uri=True) as db:
        report=screen(db,ROOT/'scratch/archive-screen')
    (ROOT/'scratch/screen.json').write_text(dump(report),encoding='utf8')
    print({k:v for k,v in report.items() if k not in ('shards','hits','rules')})
