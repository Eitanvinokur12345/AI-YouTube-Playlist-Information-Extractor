"""Index explicit archive references. Shared links are leads, never trust inheritance."""
import json, sqlite3, collections
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]


def build(db):
    ids = {r[0] for r in db.execute('SELECT id FROM subjects')}
    refs, links, unresolved = set(), set(), set()
    for sid, locator, body in db.execute('SELECT subject,locator,body FROM evidence'):
        value = json.loads(body)
        if isinstance(value, str):
            value = {'literal':value}
        if not isinstance(value, dict):
            continue
        for k in ('elements','related','source_videos','endorsement_video_ids'):
            items = value.get(k)
            if not isinstance(items,list):
                continue
            for target in items:
                if not isinstance(target,str) or not target:
                    continue
                if k in ('source_videos','endorsement_video_ids') and not target.startswith('yt:'):
                    target = 'yt:'+target
                if target != sid:
                    (refs if target in ids else unresolved).add((sid,k,target,locator))
        for k in ('literal','github','homepage','url','source_url','raw_url','direct_url','repo_url','website'):
            url = value.get(k)
            if not isinstance(url,str) or not url.startswith(('https://','http://')):
                continue
            try:
                p=urlsplit(url)
                if p.hostname and not p.username and not p.password and not p.query:
                    links.add((sid,k,url,locator))
            except ValueError:
                continue
    if db.execute("SELECT 1 FROM sqlite_master WHERE name='playlist_members'").fetchone():
        for playlist,sid,status in db.execute("SELECT playlist,subject,membership FROM playlist_members"):
            refs.add((playlist,'playlist_'+status,sid,'seen/'+sid))
    with db:
        for table, rows in [('routes',refs),('unresolved_routes',unresolved),('source_links',links)]:
            db.execute(f'DROP TABLE IF EXISTS {table}')
            db.execute(f'CREATE TABLE {table}(subject TEXT,relation TEXT,target TEXT,locator TEXT,PRIMARY KEY(subject,relation,target,locator)) WITHOUT ROWID')
            db.executemany(f'INSERT INTO {table} VALUES(?,?,?,?)',sorted(rows))
            db.execute(f'CREATE INDEX {table}_target ON {table}(target)')
    counts=collections.Counter((url,sid) for sid,_,url,_ in links)
    urls=collections.Counter(url for url,sid in counts)
    return dict(routes=len(refs),unresolved=len(unresolved),links=len(links),unique_urls=len(urls),
                shared_urls=sum(n>1 for n in urls.values()),subjects_with_urls=len({r[0] for r in links}))


if __name__=='__main__':
    with sqlite3.connect((ROOT/'scratch/research.sqlite').as_uri()+'?mode=rw',uri=True) as db:
        print(json.dumps(build(db)))
