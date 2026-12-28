"""Compare repeated archived descriptions without collapsing video provenance."""
from collections import defaultdict, Counter
import json, re
from src.research_core import ROOT,FREEZE,dump,digest,open_db,validate_review

# Scope is the reviewed frozen records. New input needs a separate review.
NOTES = dict(line.split('|') for line in """claude|The description names the assistant broadly. A reference to Claude Code may instead concern a coding client. Check the demonstrated interface before routing it.
claude-code|The generic coding claim lacks a command, repository or patch. Look for the exact task and a before/after diff before recording a repeatable workflow.
chatgpt|The product label does not identify a model, enabled tools or custom GPT. Recover the input and client context before comparing results.
anthropic|The stored company and product labels coincide. Identify the actual model, application or documentation before treating this vendor mention as a tool.
gemini|Separate the application, API and model variants. A productivity label says nothing about which input modalities were demonstrated.
openai|The publisher name doubles as the supposed tool name. Identify an endpoint or client and its operation before attributing a capability.
mcp|The generic integration description supplies neither a server nor a host. Identify the server manifest and requested permissions separately.
make|The common verb can trigger a false product match. Require visible scenario modules or explicit Make branding before attributing automation.
claude-opus|The model family is not an executable coding skill. Capture the exact model revision and task environment for comparisons.
grok|Separate a mention of the assistant from an API demonstration. Check which client and retrieval settings were visible.
perplexity|For a search demonstration, check the original query and whether each cited page actually supports the answer.
deepseek|The name could refer to a provider, model or local deployment. Establish the execution environment and model version before attributing results.
cursor|A coding category cannot distinguish editor completion from an agentic edit. Recover the starting file and the accepted change.
gpt-5|The source record names a model without its invocation settings. Separate model behavior from host tools when comparing coding outcomes.
notebooklm|Check which resources were loaded into the notebook and trace one answer to a passage in those resources.
lovable|Distinguish a visual preview from a deployed app. Verify persistence and a working interaction before describing the result as operational.
kling|Recover the starting media and motion instruction. Inspect temporal continuity rather than inferring quality from the product label.
elevenlabs|The broad audio label does not establish a specific synthesis or editing operation. Identify the actual input type and the output format.
manus|Identify a concrete task, tool calls and observable completion state before treating the entry as evidence of autonomous execution.
n8n|A usable automation needs a trigger, node configuration and error path. Check whether an exported workflow is actually available.
sora|A product mention cannot establish which footage was generated. Seek a paired input and output with a clearly identified model.
veo|Separate a model demonstration from an edited compilation. Identify which shot belongs to which request before indexing examples.
heygen|Check whether the example is an avatar, translation or editing workflow and which source assets were supplied.
flux|The shared family name does not identify a checkpoint. Preserve input settings and output dimensions before comparing image results.""".splitlines())
PROVENANCE={'source_video_id','source_url','endorsement_video_ids','slug','deleted_at','quality_score','video_quality_score','low_quality_source'}

def build(db):
    groups=defaultdict(list)
    for e in db.execute("""SELECT subject,revision,locator,sha256,body FROM evidence
            WHERE locator LIKE 'deleted_skills/%' ORDER BY subject"""):
        v=json.loads(e['body'])
        key=v.get('reason','').removeprefix('merged into ')
        vid=v.get('source_video_id','')
        if key not in NOTES or not v['reason'].startswith('merged into '):continue
        if not re.fullmatch('[a-zA-Z0-9_-]{11}',vid or ''):continue
        if v['source_url']!='https://www.youtube.com/watch?v='+vid or v['endorsement_video_ids']!=[vid]:continue
        if any(v.get(k) for k in ('tips','general_tips','slash_commands','popularity_signals')):continue
        if e['revision']!=FREEZE or digest(e['body'])!=e['sha256']:raise ValueError(e['subject'])
        fingerprint=digest(dump({k:x for k,x in v.items() if k not in PROVENANCE}))
        groups[fingerprint].append((e,v,key))
    rows=[]
    for fingerprint,members in sorted(groups.items()):
        if len(members)<2:continue
        videos={v['source_video_id'] for _,v,_ in members}
        if len(videos)!=len(members):raise ValueError('Repeated source within group')
        for e,v,key in members:
            sid=e['subject']
            vid='yt:'+v['source_video_id']
            video=db.execute('SELECT title FROM subjects WHERE id=?',(vid,)).fetchone()
            if not video:continue
            targets=[r[0] for r in db.execute('SELECT id FROM subjects WHERE id IN (?,?) ORDER BY id',('tool:'+key,'skill:'+key))]
            target_text=', '.join(targets) or 'no exact skill or tool ID'
            a={k:e[k] for k in ('revision','locator','sha256')}
            anchors=[dict(a,field=k,quote=v[k]) for k in ('description','source_url')]
            r=dict(id=sid,kind='archived_merge_audit',frozen_revision=FREEZE,anchors=anchors,
                content_group=fingerprint,group_size=len(members),video_id=vid,merge_candidates=targets,
                analyst_finding=f"Archived {v['slug']} points to {vid}. Its substantive fields match {len(members)-1} other records with different video IDs. No tips or slash commands are stored. The historical merge label {key} resolves to {target_text}.",
                use_when=NOTES[key]+' Source title for inspection: '+video[0],
                limitations="This is a repeated catalog description. Keep the video reference separate. A merge label cannot verify the target, video contents or an installable skill.",
                review_scope='Archived record comparison only. No video analysis, publisher validation or restoration.',
                analysis_credit=1,readiness_credit=0)
            validate_review(db,r)
            rows.append(r)
    return rows

if __name__=='__main__':
    with open_db(ROOT/'scratch/research.sqlite') as db:rows=build(db)
    print(len(rows),len(set(r['content_group'] for r in rows)),Counter(len(r['merge_candidates']) for r in rows))
    (ROOT/'scratch/merge-review.json').write_text(dump(rows),encoding='utf8')
