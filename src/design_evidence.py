"""Extract searchable observations from design descriptions, never infer unseen pixels."""
from collections import Counter,defaultdict
import json,re,sqlite3,hashlib
from pathlib import Path
from urllib.parse import urlsplit
ROOT=Path(__file__).resolve().parents[1]
TERMS={
 'sidebar':r'side ?bar|side navigation|left[- ]hand navigation',
 'tabs':r'tabs?|tabbed navigation',
 'grid':r'grid|bento',
 'cards':r'cards?|card-based',
 'table':r'tables?|tabular',
 'chart':r'charts?|graphs?|sparklines?|histogram',
 'map':r'maps?|geographic view',
 'search':r'search (?:bar|box|field|input)|searchable',
 'filters':r'filters?|filtering|dropdowns?',
 'forms':r'forms?|input fields?|text fields?',
 'chat':r'chat(?:bot)?|conversation(?:al)?|message bubbles?',
 'code':r'code editor|syntax highlighting|terminal|command line',
 'hero':r'hero(?: section)?|headline',
 'action':r'call[- ]to[- ]action|CTA|action button',
 'pricing':r'pricing|subscription tiers?',
 'upload':r'upload|drag[- ]and[- ]drop',
 'motion':r'animated|animations?|transitions?|parallax',
 '3d':r'3D|three-dimensional',
 'dark':r'dark (?:mode|background|theme|interface)|dark-themed|black background',
 'light':r'light (?:mode|background|theme|interface)|light-themed|white background',
 'monospace':r'mono(?:spaced?|[- ]spaced?)',
 'sans':r'sans[- ]serif',
 'serif':r'(?<!sans-)(?<!sans )serif',
 'gradient':r'gradients?',
 'mobile':r'mobile|smartphone|iPhone|Android',
 'responsive':r'responsive|adaptive layout',
}
patterns={k:re.compile(r'\b(?:'+v+r')\b',re.I) for k,v in TERMS.items()}


def extract(db):
    historical=json.loads((ROOT/'data/research_design_sources.json').read_bytes())['entries']
    entries={}
    duplicates=defaultdict(list)
    for sid,locator,sha,body in db.execute("""SELECT subject,locator,sha256,body FROM evidence
            WHERE subject LIKE 'design:%' AND locator LIKE 'designs/%' ORDER BY subject"""):
        assert hashlib.sha256(body.encode()).hexdigest()==sha
        v=json.loads(body)
        look=v['look']
        spans={}
        for key,pattern in patterns.items():
            for match in pattern.finditer(look):
                if re.search(r'\b(?:no|without|not|lacks|absence of)\s+(?:an? |any )?$',look[max(0,match.start()-20):match.start()],re.I):
                    continue
                spans[key]=[match.start(),match.end()]
                break
        url=v.get('source_url') or ''
        host=urlsplit(url).hostname
        link='missing' if not url else 'video_reference' if host in ('youtube.com','www.youtube.com','youtu.be') else 'web_reference'
        entries[sid]=dict(locator=locator,sha256=sha,description=look,mentions=spans,source_kind=link,source_url=url)
        references=[r for r in historical.get(sid,[]) if r['subject_sha256']==sha]
        if references and not url:
            entries[sid]['historical_references']=references
            entries[sid]['source_kind']='historical_video' if len(references)==1 else 'multiple_historical_videos'
        if look.strip():duplicates[look].append(sid)
    for members in duplicates.values():
        if len(members)>1:
            for sid in members:
                entries[sid]['same_description']=[m for m in members if m!=sid]
    assert len(entries)==db.execute("SELECT count(*) FROM subjects WHERE category='design'").fetchone()[0]
    return entries
