"""Attach one recorded playlist snapshot to the research database without fetching or running content."""
from pathlib import Path
import hashlib
import json
import re

PID = 'PLXbmhggI_-KI'
SID = 'playlist:'+PID
REVISION = '1b015833e5d13b142dedf96cd93c6b8efbff757a'
PATH = 'backlog-research/subsequent/live-'+PID+'.json'
COPY = 'backlog-research/subsequent/2027-01-02-'+PID+'.json'
SHA = 'b68fed9943b7ae49c735cac936fdd8a00250a249fb3e95ffc6234e4194158fe4'


def attach(db, root):
    from src.research_core import dump, digest, protected_record
    path=root/COPY
    if not path.is_file():
        if root.resolve()==Path(__file__).resolve().parents[1]:
            raise FileNotFoundError(path)
        return {}
    raw=path.read_bytes().replace(b'\r\n',b'\n')
    if hashlib.sha256(raw).hexdigest()!=SHA:
        raise ValueError('Changed playlist snapshot')
    data=json.loads(raw)
    seen=data['seen']
    current=set(data['current_ids'])
    if (data['playlist_id']!=PID or len(current)!=len(data['current_ids']) or not current<=seen.keys()
        or len(current)+data['duplicate_occurrences']!=data['returned_rows']
        or any(not re.fullmatch(r'yt:[\w-]{11}',sid,re.ASCII) or not isinstance(title,str) or
               protected_record(title) for sid,title in seen.items())):
        raise ValueError('Invalid playlist inventory')
    db.execute("""CREATE TABLE IF NOT EXISTS playlist_members(
        playlist TEXT,subject TEXT, membership TEXT, title TEXT,
        PRIMARY KEY(playlist,subject)) WITHOUT ROWID""")
    db.execute("CREATE INDEX IF NOT EXISTS playlist_member_id ON playlist_members(subject)")
    def insert(sid,title,queue,locator,value):
        body=dump(value)
        if not db.execute("SELECT 1 FROM subjects WHERE id=?",(sid,)).fetchone():
            db.execute("INSERT INTO subjects VALUES(?,?,?,?,?,?,?)",
                       (sid,sid.split(':')[0],queue,0,title,'','subsequent'))
            db.execute("INSERT INTO search VALUES(?,?,?)",(sid,title,title))
        db.execute("""INSERT OR IGNORE INTO evidence(subject,revision,path,locator,kind,sha256,body)
                      VALUES(?,?,?,?,?,?,?)""",(sid,REVISION,PATH,locator,'playlist_metadata',digest(body),body))
    insert(SID,'YouTube · '+PID,'review_source_configuration','playlist_id',PID)
    for sid,title in seen.items():
        insert(sid,title,'acquire_video_evidence','seen/'+sid,title)
        db.execute("INSERT OR REPLACE INTO playlist_members VALUES(?,?,?,?)",
                   (SID,sid,'current' if sid in current else 'historical',title))
    # Read only the reviewed caption set at its exact source revision.
    from src.research_core import GitStore, transcript_kind
    store=GitStore(root,REVISION)
    try:
        for sid,ref in json.loads((root/'backlog-research/subsequent/2027-01-02-caption-index.json').read_bytes()).items():
            if sid not in seen or ref['path'] not in ('data/processed/'+sid[3:]+'.json','data/_pending/'+sid[3:]+'.json'):
                raise ValueError('Invalid playlist caption reference')
            value=store.get(ref['path'])
            body=dump(value)
            if (digest(body)!=ref['sha256'] or value.get('video_id')!=sid[3:] or
                transcript_kind(value)!='transcript_candidate' or protected_record(value)):
                raise ValueError('Caption evidence mismatch: '+sid)
            db.execute("""INSERT OR IGNORE INTO evidence(subject,revision,path,locator,kind,sha256,body)
                          VALUES(?,?,?,?,?,?,?)""",(sid,REVISION,ref['path'],ref['path'][5:],
                          'transcript_candidate',ref['sha256'],body))
            db.execute("UPDATE subjects SET queue='review_transcript' WHERE id=? AND finding_count=0",(sid,))
            db.execute("UPDATE search SET text=? WHERE id=? AND instr(text,?)=0",
                       (value['transcript'],sid,value['transcript']))
    finally:
        store.close()
    summary=dict(id=SID,url='https://www.youtube.com/playlist?list='+PID,checked_at=data['checked_at'],
                 current=len(current),historical=len(seen)-len(current),total_seen=len(seen),
                 duplicate_occurrences=data['duplicate_occurrences'],pages=data['pages_read'],
                 inaccessible_occurrences=len(data['inaccessible']),snapshot_sha256=SHA,analysis_credit=0)
    return dict(playlist_snapshot=summary,total_subjects=db.execute("SELECT count(*) FROM subjects").fetchone()[0],
        subsequent_subjects=db.execute("SELECT count(*) FROM subjects WHERE cohort='subsequent'").fetchone()[0],
        open_subjects=db.execute("SELECT count(*) FROM subjects WHERE finding_count=0").fetchone()[0],
        queues=dict(db.execute("SELECT queue,count(*) FROM subjects GROUP BY queue")))


if __name__=='__main__':
    from src.research_core import ROOT,open_db,dump
    from src.archive_routes import build
    with open_db(ROOT/'scratch/research.sqlite') as db:
        metrics=attach(db,ROOT)
        metrics['navigation']=build(db)
        for key,value in metrics.items():
            db.execute('INSERT OR REPLACE INTO meta VALUES(?,?)',(key,dump(value)))
        print(dump(metrics))
