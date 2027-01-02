(()=>{'use strict';
const $=id=>document.getElementById(id), state={mode:'sources',rows:[],artifacts:[],examples:[],scanHashes:new Set(),limit:30,cache:new Map(),request:0};
const names={format:'פורמטים',playlist:'פלייליסטים',arxiv:'מאמרים',package:'חבילות',skill:'סקילים',tool:'כלים',prompt:'פרומפטים',yt:'סרטונים',connector:'מחברים',repo:'מאגרים',url:'קישורים',archived:'ארכיון',design:'עיצובים',model:'מודלים'};
const queues={legacy_finding:'יש ממצא ביומן',resolve_publisher:'ממתין למקור המפרסם',acquire_video_evidence:'חסרה ראיית וידאו',review_stored_record:'ממתין לניתוח',retrieve_primary_source:'ממתין לשליפת מקור',review_transcript:'תמליל ממתין לניתוח',review_fragment:'קטע תמליל לבדיקה',review_source_configuration:'הגדרת מקור לבדיקה'};
function el(tag,text,cls){const e=document.createElement(tag);if(text!==undefined)e.textContent=text;if(cls)e.className=cls;return e;}
function link(label,url){const a=el('a',label);const parsed=new URL(url,location.href);if(!['https:','http:'].includes(parsed.protocol))throw Error('Invalid URL');a.href=parsed.href;a.target='_blank';a.rel='noopener noreferrer';return a;}
async function json(url){const r=await fetch(url);if(!r.ok)throw Error('Failed '+url);return r.json();}
function routeLink(id,label=id){
 const a=el('a',label);a.href='#item='+encodeURIComponent(id);a.dir='auto';return a;
}
function follow(){
 if(!location.hash.startsWith('#item='))return;
 const id=decodeURIComponent(location.hash.slice(6)),key=id.split(':')[0];
 if(!state.manifest.categories.some(c=>c.category===key))return;
 $('membership').value='';$('category').value=key;$('queue').value='';$('prompt-state').value='';$('query').value=id;
 mode('catalog');$('search-controls').scrollIntoView();
}
function promptCard(article,p){
 const labels={stored:'נוסח שמור · ייתכן שחסר הקשר',fragment:'קטע חלקי · ייתכן שהטקסט נקטע',missing:'לא נשמר נוסח מקורי',review_required:'הנוסח ממתין לבדיקה לפני הצגה',withheld_instruction:'הטקסט הוסתר בגלל סימון להוראות חריגות',withheld_secret:'ערך רגיש אפשרי הוסתר'};
 article.append(el('p',p.topic+' · '+labels[p.status],p.status==='stored'?'meta':'screen-note'));
 if(p.purpose){const purpose=el('p',p.purpose);purpose.dir='auto';article.append(purpose);}
 if(p.text){
  const pre=el('pre',p.text,'prompt-body');pre.dir='auto';article.append(pre);
  if(p.status==='stored'){
   const b=el('button','העתקת נוסח');b.type='button';
   b.onclick=async()=>{try{await navigator.clipboard.writeText(p.text);b.textContent='הנוסח הועתק';}
    catch{const selection=getSelection(),range=document.createRange();range.selectNodeContents(pre);selection.removeAllRanges();selection.addRange(range);b.textContent='הטקסט סומן · Ctrl+C להעתקה';}};
   article.append(b);
  }
 }
 const links=el('div',undefined,'links');
 if(p.source_url)links.append(link('לסרטון המקור',p.source_url));
 if(p.video_id)links.append(routeLink(p.video_id,'כרטיס הסרטון'));
 for(const id of p.identical_text||[])links.append(routeLink(id,'נוסח זהה · '+id));
 article.append(links);
}
function connections(article,row){
 if(row.video_url)article.append(link('צפייה ב־YouTube',row.video_url));
 if(row.playlist)article.append(routeLink(row.playlist.id,row.playlist.status==='current'?'חבר בפלייליסט החדש':'בפלייליסט בעבר בלבד'));
 if(row.snapshot){
  const s=row.snapshot;article.append(link('פתיחת הפלייליסט ב־YouTube',s.url),el('p',s.checked_at.slice(0,10)+' · '+s.current+' סרטונים נגישים · '+s.historical+' בעבר בלבד · '+s.inaccessible_occurrences+' הופעות לא נגישות · '+s.duplicate_occurrences+' הופעות חוזרות'));
 }
 if(row.format){
  const f=row.format,p=el('p',f.description||'התיאור ממתין לבדיקה');p.dir='auto';article.append(el('small',f.kind),p);
  if(f.source_url)article.append(link('סרטון המקור',f.source_url));
  if(f.video_id)article.append(routeLink(f.video_id,'כרטיס הסרטון'));
 }
 if(row.prompt)promptCard(article,row.prompt);
 if(row.paper){
  const paper=row.paper;
  article.append(el('p',paper.authors.slice(0,6).join(', ')+(paper.authors.length>6?' …':'')),el('small',paper.categories.join(' · ')+' · v'+paper.version));
  const links=el('div',undefined,'links');
  links.append(link('תקציר ב־arXiv',paper.url),link('PDF לגרסה זו',paper.pdf));article.append(links);
  article.append(el('p','פרטי המאמר הותאמו למזהה ב־arXiv. הקישור לקובץ נגזר מהמזהה.','meta'));
 }
 const design=state.designs?.[row.id];
 if(design){
  const p=el('p',design.description||'אין תיאור שמור');p.dir='auto';article.append(p);
  article.append(el('small','אזכורים בתיאור בלבד · '+Object.keys(design.mentions).join(' · ')));
  if(design.source_url)article.append(link(design.source_kind==='video_reference'?'סרטון מקור לבדיקה':'עמוד מקור לבדיקה',design.source_url));
  else if(design.historical_references?.length){
   article.append(el('p',design.historical_references.length>1?'נמצאו מספר סרטונים בגרסאות קודמות. השיוך אינו חד־משמעי.':'קישור ששוחזר מהארכיון לפי שם ותיאור זהים. תוכן הסרטון לא אומת.'));
   for(const ref of design.historical_references){
    const links=el('div',undefined,'links');
    links.append(link('סרטון ב־YouTube',ref.url),link('גרסת המקור · רשומה '+ref.offset,state.manifest.source_raw_base+ref.revision+'/data/designs.json'));
    if(ref.catalog_id)links.append(routeLink(ref.catalog_id,'כרטיס הסרטון'));
    article.append(links);
   }
  }else article.append(el('p','חסרה כתובת מקור','screen-note'));
  for(const id of design.same_description||[])article.append(routeLink(id,'תיאור זהה · '+id));
 }
 const context=state.triage[row.id];
 if(context){
  const labels={remote_installer:'הוראה להורדה והרצה מיידית של סקריפט חיצוני. אין להריץ ללא בדיקת הקובץ.',secret_in_chat:'בקשה לצרף מפתח סודי לשיחה. אין להדביק מפתחות בצ׳אט.',privacy_warning:'אזהרת פרטיות במקור',security_discussion:'דיון בדוגמת אבטחה',attack_example:'דוגמה להוראה עוינת',connector_secret_input:'הזנת מפתח במחבר חיצוני',untrusted_comment_instruction:'הוראה בתגובה של צד שלישי',quotation_direction_marks:'סימני כיווניות בציטוט',embedded_override:'הוראה משובצת להתעלם מהנחיות קודמות',untrusted_password_comment:'תגובה המזכירה פרסום סיסמאות',bypass_description:'תיאור עקיפת הגנות',interface_description:'תיאור ממשק להזנת מפתח',local_env_setup:'הגדרת קובץ סודות מקומי',unverified_key_setup:'הנחיות לא מאומתות להגדרת מפתח',pipeline_mention:'אזכור הרצה ישירה של הורדה'};
  article.append(el('p','בדיקת תוכן · '+(labels[context]||context),'screen-note'));
 }
 article.append(routeLink(row.id,'קישור ישיר לרשומה'));
 for(const [key,label] of [['outgoing','פריטים מקושרים'],['incoming','מקושרים לכאן'],['missing','יעדים חסרים']]){
  const pairs=row.routes?.[key];if(!pairs?.length)continue;
  const d=el('details');d.dataset.route=key;d.append(el('summary',label+' ('+pairs.length+')'));
  d.addEventListener('toggle',()=>{
   if(!d.open||d.childElementCount>1)return;
   for(const [relation,id] of pairs){
    const p=el('p');p.append(key==='missing'?el('code',id):routeLink(id),el('small',' · '+relation));d.append(p);
   }
  });article.append(d);
 }
 for(const f of row.findings){
  if(f.classification){
   article.append(el('p',f.classification==='possible_embedded_secret'?'ערך רגיש אפשרי הוסתר. אין להריץ את הרשומה.':'רשומת ארכיון בלבד · '+f.classification,'screen-note'));
   for(const id of f.duplicate_ids)article.append(routeLink(id,'עותק ביומן נוסף'));
  }
  if(f.quarantined_template)article.append(el('p','תבנית בהסגר · לא נבדקה בהרצה','screen-note'));
  if(f.evidence_audit){
   const a=f.evidence_audit;
   article.append(el('strong',({source_match:'מקור תואם ביעד אפשרי',label_only:'התאמת שם בלבד',unresolved:'לא נמצא יעד מדויק'})[f.retention]));
   if(a.tip_count)article.append(el('p',a.shared_across_reasons+' מתוך '+a.tip_count+' טיפים מופיעים גם תחת סיבות מחיקה אחרות.'));
   if(a.make_marker===false)article.append(el('p','האזכור של Make דורש בירור. בכותרת ובטיפים אין אזכור מפורש של Make.com או Integromat.','screen-note'));
  }
  if(f.retention){
   article.append(el('strong','בדיקת מקור לאחר הסרה'));
   if(f.video_id)article.append(routeLink(f.video_id,'סרטון המקור בקטלוג'));
   for(const c of f.candidates){
    const line=el('p');line.append(routeLink(c.id),el('span',c.source_fields.length?(f.evidence_audit?' · התאמה בשדה ':' · כתובת זהה בשדה ')+c.source_fields.join(', '):' · מועמד לפי שם או מזהה בלבד'));article.append(line);
   }
  }
  if(f.content_group){
   const d=el('details');d.append(el('summary','רשומות עם תוכן זהה ומקורות שונים'));
   d.addEventListener('toggle',()=>{
    if(!d.open||d.childElementCount>1)return;
    for(const other of state.rows){
     if(other.id===row.id||!other.findings.some(x=>x.content_group===f.content_group))continue;
     const p=el('p');p.append(routeLink(other.id,other.findings.find(x=>x.content_group===f.content_group).analyst_finding.split('.')[0]));d.append(p);
    }
   });article.append(d);
   if(f.merge_candidates.length){
    article.append(el('small','יעדי מיזוג אפשריים בלבד'));
    for(const id of f.merge_candidates)article.append(routeLink(id));
   }
  }
  for(const [key,label] of [['review_scope','היקף הבדיקה'],['analyst_finding','ממצא'],['use_when','שימוש ובדיקה'],['limitations','מגבלות']]){
   if(f[key]){const p=el('p',f[key]);p.dir='auto';article.append(el('strong',label),p);}
  }
 }
 for(const ex of state.examples.filter(e=>e.subject_id===row.id)){
  const b=el('button','צפייה בתוצר');b.onclick=()=>{$('example-select').value=ex.id;mode('examples');};article.append(b);
 }
}
function render(){const q=$('query').value.toLowerCase().trim(),queue=$('queue').value;let rows=state.mode==='sources'?state.artifacts:state.rows;
 const videoMode=state.mode==='catalog'&&$('category').value==='yt';
 $('membership-control').hidden=!videoMode;
 const membership=videoMode?$('membership').value:'';
 $('snapshot').hidden=!membership;
 if(membership)rows=rows.filter(r=>r.playlist?.status===membership);
 if(state.mode==='catalog'&&rows.some(r=>r.id=== $('query').value.trim()))rows=rows.filter(r=>r.id===$('query').value.trim());
 const showPrompts=state.mode==='catalog'&&$('category').value==='prompt';
 $('prompt-control').hidden=!showPrompts;
 if(showPrompts&&$('prompt-state').value)rows=rows.filter(r=>r.prompt?.status===$('prompt-state').value);
 rows=rows.filter(r=>(!q||(q.startsWith('design+')&&q.split('+').slice(1).every(t=>Object.hasOwn(state.designs?.[r.id]?.mentions||{},t)))||[r.id,r.title,r.playlist?.title,r.video_url,r.format?.description,r.format?.kind,r.prompt?.text,r.prompt?.purpose,r.prompt?.topic,...(Array.isArray(r.findings)?r.findings.flatMap(f=>[f.classification,f.analyst_finding,f.use_when]):[]),r.repository,r.path,r.skill_name,...(r.paper?.authors||[]),...(r.paper?.categories||[]),state.designs?.[r.id]?.description,...(r.subjects||[])].join(' ').toLowerCase().includes(q))&&(state.mode!=='catalog'||!queue||r.queue===queue));
 $('count').textContent=rows.length.toLocaleString('he-IL')+' התאמות';$('results').replaceChildren();
 for(const row of rows.slice(0,state.limit)){
  const article=el('article',undefined,'record');
  if(state.mode==='sources'){
   article.append(el('h2',row.repository+' / '+row.path));article.append(el('div',row.retrieval_status==='hash_verified'?'קובץ המקור נשלף והגיבוב תואם':'הקובץ עדיין לא אומת',row.retrieval_status==='hash_verified'?'verified':'meta'));
   for(const id of row.subjects)article.append(routeLink(id));const links=el('div',undefined,'links');links.append(link('קובץ מקור ישיר',row.raw_url),link('חבילת המקור באותה גרסה','https://github.com/'+row.repository+'/tree/'+row.revision));article.append(links);
   const d=el('details');d.append(el('summary','ראיות, גיבוב והיקף בדיקה'));d.append(el('p','SHA-256: '),el('code',row.sha256));d.append(el('p',state.scanHashes.has(row.sha256)?'Defender: לא זוהה ממצא בקובץ שהורד. אין בכך אישור להרצה, לתלויות או לשירותים מרוחקים.':'סריקת אנטי־וירוס לקובץ המדויק עדיין לא תועדה.'));
   for(const ref of row.findings)d.append(link('ממצא: '+ref,'../'+ref));article.append(d);
  }else{
   article.append(el('h2',row.title),el('code',row.id),el('div',(queues[row.queue]||row.queue)+' · '+(row.cohort==='frozen'?'ארכיון קפוא':'תוספת מאוחרת'),'meta'));
   connections(article,row);const d=el('details');d.append(el('summary','מקורות וממצאים'));
   for(const f of row.findings)d.append(link('ממצא #'+f.offset,'../'+f.path+'#/'+f.offset));
   if(!row.prompt&&!row.findings.some(f=>f.classification==="possible_embedded_secret"))for(const e of row.evidence){const p=el('p');p.append(link(e.locator,state.manifest.source_raw_base+e.revision+'/'+e.path),el('span',' · '+e.kind));d.append(p);}
   const sources=state.artifacts.filter(a=>a.subjects.includes(row.id));for(const a of sources)d.append(link('מקור מפרסם: '+a.path,a.raw_url));article.append(d);
  }$('results').append(article);
 }$('more').hidden=rows.length<=state.limit;
}
async function category(){const token=++state.request,key=$('category').value;$('count').textContent='טוען רשומות…';$('query').placeholder=key==='prompt'?'חיפוש בנוסח, במטרה או בנושא':key==='design'?'לדוגמה design+dark+sidebar או טקסט חופשי':'שם, מזהה, קובץ או מפרסם';if(key==='design'&&!state.designs)state.designs=(await json('research/design-evidence.json')).entries;if(!state.cache.has(key)){const r=await fetch('research/'+key+'.jsonl');if(!r.ok)throw Error('Partition unavailable');state.cache.set(key,(await r.text()).trim().split('\n').filter(Boolean).map(JSON.parse));}if(token!==state.request)return;if(state.mode!=='catalog')return;state.rows=state.cache.get(key);state.limit=30;render();}
function example(){const e=state.examples.find(e=>e.id===$('example-select').value);if(!e)return;$('example-detail').replaceChildren();const input=el('div');input.append(routeLink(e.subject_id,'לרשומת המקור בארכיון'),el('h2',e.title),el('div','הפרומפט שניתן'),el('pre',e.prompt));const output=el('div');output.append(el('h2','הכלי והתוצר'),el('p',e.tool),el('p',e.outcome),el('p','מצב: '+e.status_label),el('p','בדיקה: '+e.acceptance));if(e.source_url)output.append(link('המקור המדויק',e.source_url));output.append(link('פתח את התוצר',e.output_url));$('example-detail').append(input,output);$('preview').src=e.output_url;}
function mode(next){$('membership-control').hidden=true;$('snapshot').hidden=true;$('prompt-control').hidden=true;if(next!=='catalog'&&location.hash.startsWith('#item='))history.replaceState(null,'',location.pathname+location.search);state.mode=next;state.limit=30;for(const b of document.querySelectorAll('[data-mode]'))b.setAttribute('aria-pressed',String(b.dataset.mode===next));$('search-controls').hidden=next==='examples';$('results').hidden=next==='examples';$('count').hidden=next==='examples';$('examples').hidden=next!=='examples';$('category-control').hidden=next!=='catalog';$('queue-control').hidden=next!=='catalog';$('more').hidden=true;if(next==='catalog')category().catch(fail);else if(next==='examples')example();else render();}
function fail(error){$('count').textContent='הטעינה נכשלה. נסה לרענן את העמוד.';console.error(error);}
async function start(){const [manifest,artifacts,examples,security,triage,skills,skillScan]=await Promise.all([json('research/manifest.json'),json('../data/research_artifacts.json'),json('../data/research_examples.json'),json('../data/research_security.json'),json('../data/research_triage.json'),json('../data/research_skills.json'),json('../data/research_skill_scan.json')]);state.triage=triage.subjects;state.manifest=manifest;const files=new Map();
for(const a of [...artifacts.artifacts,...skills.artifacts]){
 const key=a.raw_url+'#'+a.sha256,prior=files.get(key);
 files.set(key,prior?{...a,...prior,skill_name:a.skill_name,subjects:[...new Set([...prior.subjects,...a.subjects])]}:a);
}
state.artifacts=Array.from(files.values());state.examples=examples.examples;if(security.result==='no_detection'&&security.exit_code===0)state.scanHashes=new Set(security.source_artifact_hashes);if(skillScan.result==="no_detection"&&skillScan.exit_code===0)for(const h of skillScan.source_artifact_hashes)state.scanHashes.add(h);
const s=manifest.summary,ps=s.playlist_snapshot;
$('snapshot').append(el('span','תמונת מצב מ־'+ps.checked_at.slice(0,10)+' · '+ps.current+' נגישים · '+ps.historical+' בעבר בלבד · '+ps.inaccessible_occurrences+' הופעות לא נגישות · '),link('לפלייליסט',ps.url));
$('summary').textContent=s.total_subjects.toLocaleString('he-IL')+' מזהים ממופים · '+s.queues.legacy_finding.toLocaleString('he-IL')+' עם ממצא · '+s.open_subjects.toLocaleString('he-IL')+' ממתינים לניתוח';
for(const c of manifest.categories){const o=el('option',(names[c.category]||c.category)+' ('+c.subjects.toLocaleString('he-IL')+')');o.value=c.category;$('category').append(o);}$('category').value='skill';
for(const e of state.examples){const o=el('option',e.title);o.value=e.id;$('example-select').append(o);}render();window.addEventListener('hashchange',follow);follow();}
$('membership').addEventListener('change',render);
$('playlist-shortcut').onclick=()=>{
 if(location.hash)history.replaceState(null,'',location.href.split('#')[0]);
 $('query').value='';$('queue').value='';$('category').value='yt';$('membership').value='current';mode('catalog');
};
$('query').addEventListener('input',()=>{state.limit=30;render();});$('queue').addEventListener('change',render);$('prompt-state').addEventListener('change',render);$('category').addEventListener('change',()=>{$('membership').value='';category().catch(fail);});$('more').addEventListener('click',()=>{state.limit+=30;render();});$('example-select').addEventListener('change',example);for(const b of document.querySelectorAll('[data-mode]'))b.addEventListener('click',()=>mode(b.dataset.mode));start().catch(fail);
})();
