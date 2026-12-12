"""Immutable model-output receipts. A receipt is evidence, not a verified finding."""
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
import re


def save_receipt(data, video_id, response):
    if not re.fullmatch(r'[A-Za-z0-9_-]{11}',video_id):
        raise ValueError('Invalid video ID')
    raw=json.dumps(response,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
    sha=hashlib.sha256(raw).hexdigest()
    relative=Path('research_evidence/videos')/video_id/(sha+'.json')
    path=data/relative
    record={'schema_version':1,'video_id':video_id,'source_url':'https://www.youtube.com/watch?v='+video_id,
            'recorded_at':datetime.now(timezone.utc).isoformat(),'output_sha256':sha,
            'review_status':'unreviewed_model_output','analysis_credit':0,'readiness_credit':0,
            'response':response}
    path.parent.mkdir(parents=True,exist_ok=True)
    if not path.exists():
        path.write_text(json.dumps(record,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')
    return relative.as_posix()
