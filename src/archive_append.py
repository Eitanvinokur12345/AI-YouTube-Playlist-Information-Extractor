"""Apply reviewed frozen batches atomically without rebuilding immutable evidence."""
import argparse
from src.research_core import ROOT,open_db,read,dump,validate_review

def apply(db,path):
    path=path.resolve()
    if path.parent!=(ROOT/'backlog-research/batches').resolve() or path.suffix!='.json':
        raise ValueError('Select an archive batch')
    relative=path.relative_to(ROOT).as_posix()
    rows=read(path)
    if not isinstance(rows,list) or not rows:raise ValueError('Expected nonempty review list')
    with db:
        db.execute('BEGIN IMMEDIATE')
        for offset,row in enumerate(rows):
            validate_review(db,row)
            sid=row['id']
            db.execute('INSERT INTO findings VALUES(?,?,?,?)',(sid,relative,offset,dump(row)))
            db.execute("UPDATE subjects SET queue='legacy_finding',finding_count=1 WHERE id=?",(sid,))
            db.execute('DELETE FROM leases WHERE subject=?',(sid,))
        summary=dict(queues=dict(db.execute('SELECT queue,count(*) FROM subjects GROUP BY queue')),
            open_subjects=db.execute('SELECT count(*) FROM subjects WHERE finding_count=0').fetchone()[0],
            frozen_open_subjects=db.execute("SELECT count(*) FROM subjects WHERE cohort='frozen' AND finding_count=0").fetchone()[0],
            legacy_finding_subjects=db.execute("SELECT count(*) FROM subjects WHERE cohort='frozen' AND finding_count>0").fetchone()[0])
        for key,value in summary.items():
            db.execute('UPDATE meta SET value=? WHERE key=?',(dump(value),key))
    return summary

if __name__=='__main__':
    from pathlib import Path
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('batch',type=Path)
    with open_db(ROOT/'scratch/research.sqlite') as db:
        print(dump(apply(db,parser.parse_args().batch)))
