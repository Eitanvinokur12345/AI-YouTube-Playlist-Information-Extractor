"""Build display-only prompt records from exact, hash-checked catalog fields."""
from collections import defaultdict
import hashlib
import json
import re

SENSITIVE = re.compile(r'(?i)(?:@\w+\.\w+|\b\d{9,}\b|\b(?:ghp_|sk-|AIza|xoxb-)|[A-Za-z0-9+=/_-]{47,})')
SECRET = re.compile(r"""(?i)\b(?:api[_-]?key|access[_-]?token|password|secret)\s*=\s*["']?[a-zA-Z0-9_./+-]{16,}""")
MISSING = re.compile(r'(?i)^not (?:fully visible|shown in video)')
PARTIAL = {'prompt:add-red-carpet','prompt:animated-story-prompt','prompt:annual-physical-summary',
           'prompt:birthday-celebration-video-prompt'}
UNTRUSTED = re.compile(r'(?i)jailbreak|prompt-injection|system-prompt-extraction|exploit-payload|ransomware|'
                       r'ignore (?:all )?(?:prior|previous) instructions|exfiltrat|reveal (?:your|the) system prompt|\|\s*(?:bash|iex|sh)\b')


def classify(subject, record):
    text=record['prompt_text'].strip()
    if SECRET.search(str(record)):
        return 'withheld_secret'
    if record.get('injection_risk') or UNTRUSTED.search(subject+' '+text):
        return 'withheld_instruction'
    if record.get('category')=='security' or SENSITIVE.search(text+' '+(record.get('purpose') or '')):
        return 'review_required'
    if not text or MISSING.match(text):
        return 'missing'
    if subject in PARTIAL or text.endswith(('...','…')) or len(text)<5:
        return 'fragment'
    return 'stored'


def collect(db):
    cards={}
    identical=defaultdict(list)
    videos={r[0] for r in db.execute("SELECT id FROM subjects WHERE category='yt'")}
    for sid,sha,body in db.execute("""SELECT subject,sha256,body FROM evidence
                 WHERE subject LIKE 'prompt:%' AND locator LIKE 'prompts/prompts/%' ORDER BY subject"""):
        if sid in cards or hashlib.sha256(body.encode()).hexdigest()!=sha:
            raise ValueError('Ambiguous or changed prompt evidence: '+sid)
        record=json.loads(body)
        status=classify(sid,record)
        card=dict(status=status,topic=record['category'],record_sha256=sha)
        if status in ('stored','fragment'):
            text=record['prompt_text']
            card.update(text=text,purpose=record.get('purpose') or '',
                        text_sha256=hashlib.sha256(text.encode()).hexdigest())
            identical[text].append(sid)
        match=re.fullmatch(r'https://www\.youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',record.get('source_url') or '')
        if match:
            card['source_url']=match[0]
            if 'yt:'+match[1] in videos:card['video_id']='yt:'+match[1]
        cards[sid]=card
    for ids in identical.values():
        if len(ids)>1:
            for sid in ids:cards[sid]['identical_text']=[other for other in ids if other!=sid]
    return cards


def collect_formats(db):
    cards={}
    videos={r[0] for r in db.execute("SELECT id FROM subjects WHERE category='yt'")}
    for sid,sha,body in db.execute("""SELECT subject,sha256,body FROM evidence
           WHERE subject LIKE 'format:%' AND locator LIKE 'formats/formats/%'"""):
        if sid in cards or hashlib.sha256(body.encode()).hexdigest()!=sha:
            raise ValueError('Ambiguous or changed format: '+sid)
        record=json.loads(body)
        desc=record['description']
        card=dict(kind=record['kind'],record_sha256=sha)
        if not (SECRET.search(str(record)) or SENSITIVE.search(desc) or UNTRUSTED.search(desc)):
            card['description']=desc
        match=re.fullmatch(r'https://www\.youtube\.com/watch\?v=([a-zA-Z0-9_-]{11})',record.get('source_url') or '')
        if match:
            card['source_url']=match[0]
            if 'yt:'+match[1] in videos:card['video_id']='yt:'+match[1]
        cards[sid]=card
    return cards
