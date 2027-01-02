"""Cross-check public cards and blocked credentials against local evidence. Prints counts only."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from src.archive_lookup import lookup
from src.prompt_cards import SECRET
from mcp_server.archive_tools import archive_get, categories, partition

db = sqlite3.connect((ROOT/'scratch/research.sqlite').as_uri()+'?mode=ro', uri=True)
manifest = json.loads((ROOT/'docs/research/manifest.json').read_bytes())
ids = set()
for item in manifest['categories']:
    part = partition(item['category'], item['sha256'])
    assert len(part) == item['subjects'] and not ids.intersection(part)
    ids.update(part)
assert ids == {r[0] for r in db.execute('SELECT id FROM subjects')}
cards = partition('prompt', categories()['prompt'])
seen = set()
for sid, body, sha in db.execute("""SELECT subject,body,sha256 FROM evidence
        WHERE subject LIKE 'prompt:%' AND locator LIKE 'prompts/prompts/%'"""):
    p = cards[sid]['prompt']
    assert sid not in seen
    seen.add(sid)
    record = json.loads(body)
    assert hashlib.sha256(body.encode()).hexdigest() == sha == p['record_sha256']
    if p['status'] in ('stored','fragment'):
        assert p['text'] == record['prompt_text']
        assert hashlib.sha256(p['text'].encode()).hexdigest() == p['text_sha256']
        for other in p.get('identical_text', []):
            duplicate = cards[other]['prompt']
            assert sid in duplicate['identical_text'] and duplicate['text'] == p['text']
    else:
        assert not {'text','purpose','text_sha256'}.intersection(p)
    if 'video_id' in p:
        assert p['video_id'] in ids and record['source_url'] == 'https://www.youtube.com/watch?v='+p['video_id'][3:]
assert seen == set(cards)
protected = set()
tokens = set()
for sid, body in db.execute("""SELECT subject,body FROM evidence WHERE
          (subject LIKE 'prompt:%' OR subject LIKE 'archived:%') AND instr(body,'=')>0"""):
    for match in SECRET.finditer(str(json.loads(body))):
        token = re.split(r"""=\s*["']?""", match.group(), maxsplit=1)[-1]
        assert len(token)>=16
        tokens.add(token.encode())
        protected.add(sid)
assert 'prompt:install-magic-mcp-server' in protected
for sid in protected:
    output = (archive_get(sid)+json.dumps(lookup(db,sid))).encode()
    assert not any(t in output for t in tokens), sid
for path in [*(ROOT/'docs/research').glob('*.*'), *(ROOT/'data').glob('research_*.json')]:
    raw = path.read_bytes()
    assert not any(t in raw for t in tokens), path.name
print('Verified',len(ids),'IDs,',len(seen),'cards,',sum('video_id' in r['prompt'] for r in cards.values()),
      'video references,',len(protected),'protected records',Counter(r['prompt']['status'] for r in cards.values()))

videos = partition('yt', categories()['yt'])
formats = partition('format', categories()['format'])
for sid, body, sha in db.execute("""SELECT subject,body,sha256 FROM evidence
        WHERE subject LIKE 'format:%' AND locator LIKE 'formats/formats/%'"""):
    card = formats[sid]['format']
    assert formats[sid]['findings']
    assert hashlib.sha256(body.encode()).hexdigest() == sha == card['record_sha256']
    assert card['description']==json.loads(body)['description']
    assert card['source_url']==json.loads(body)['source_url']
    if 'video_id' in card:
        assert card['video_id'] in videos
from src.archive_playlist import SID, COPY, SHA, REVISION, PATH
import subprocess
raw = (ROOT/COPY).read_bytes().replace(b'\r\n',b'\n')
assert hashlib.sha256(raw).hexdigest()==SHA
assert raw == subprocess.check_output(['git','show',REVISION+':'+PATH],cwd=ROOT)
reference=json.loads(raw)
playlist=partition('playlist',categories()['playlist'])[SID]
members={sid:video['playlist'] for sid,video in videos.items() if 'playlist' in video}
assert set(members)==set(reference['seen'])
assert {s for s,m in members.items() if m['status']=='current'}==set(reference['current_ids'])
assert set(map(tuple,playlist['routes']['outgoing']))=={('playlist_'+m['status'],s) for s,m in members.items()}
for sid,m in members.items():
    assert m['title']==reference['seen'][sid] and m['id']==SID
    assert ['playlist_'+m['status'],SID] in videos[sid]['routes']['incoming']
    assert videos[sid]['video_url']=='https://www.youtube.com/watch?v='+sid[3:]
assert db.execute('PRAGMA integrity_check').fetchone()[0]=='ok'
print('Verified',len(formats),'formats,',sum('video_id' in r['format'] for r in formats.values()),'linked videos,',
      len(members),'playlist members,',sum(bool(videos[s]['findings']) for s in members),'with findings')
