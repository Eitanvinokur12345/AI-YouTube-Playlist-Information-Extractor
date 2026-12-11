# Frozen research ledger

Membership is pinned to commit `2ce91d7becac95063a9842fd01cf0998b1ae16ea`. Each line in `scope.jsonl.gz` is a JSON pair of stable subject ID and occurrence locators. Read with Python's gzip module or zcat. Counts are in scope-summary.json. These are independently reviewable subjects, including configured sources, archived rows and discovery queries, not a count of unique products. An element and a video about it require different evidence. A single publisher review can support multiple records when identity is established.

Locators resolve within the frozen tree: e.g. `social_intake/items/8` means array index 8 in data/social_intake.json, `processed/ID.json` is under data, and `../config` means root config.json. The same ID retains its acquisition lanes. YouTube IDs, GitHub owner/repo and arXiv work IDs normalize across supported URL variants. Other URLs are preserved conservatively. Case, aliases, embedded links, overlapping descriptions and non-identical mirrors can require manual reconciliation. A shared slug can have several source rows: inspect all before closing it. Frozen source bytes remain in Git.

Each batch contains closed research IDs and their findings. For the current balance, take the union of batch IDs, intersect with scope, then subtract from the frozen IDs. Read exceptions separately; these remain open. Existing catalog stage, verified links and mining flags are leads to prior evidence, not a research completion mark. Check the frozen catalog and original_sources matches before repeating work. Preserve archive status. Group later discoveries in subsequent.json, which records the exact main revision last compared. Never grow scope with later arrivals. Use a separate evidence reference to update the status of a previously unreadable item.

Batch 001 reviews 11 video transcripts, 11 publisher documents and 17 extracted prompt records. Prompt bodies stay in the frozen prompts.json at the supplied offsets. Video interpretations do not imply that linked templates were recovered. Publisher review covers identity, practical use, runtime, data handling and static indicators on named files. Package-wide antivirus clearance is outstanding. Read the two skill documents via raw URLs and fetch their companion folders at the same revision when needed. No upstream code was executed.

Resume with unconfirmed videos that have actual text and intake URLs absent from mined_state. For short caption-only or intro-only clips, try existing visual/acquisition lanes. For exceptions with no direct record, inspect the listed occurrences for alternate evidence. Verify a saved finding on main before counting it. Final reconciliation also requires verifying scope coverage against remaining historical stores and checking unresolved identity/scan exceptions.

### Checkpoint after batch 003

At source snapshot `090788071c8f316db9a57448f9e5d50a67191b6b`, the 1,762 post-freeze IDs matched the key set already in subsequent.json. Its occurrence offsets still refer to its own compared_main revision.

The union of batches 001–003 contains 134 distinct frozen IDs (42,146 open). Batch 003 adds 30 prompt records, six transcript interpretations, one publisher problem statement and 14 publisher-linked IDs. Those 14 represent eight original reviews: five skill packages and three connector repositories. Alias rows link to the full review. Stored prompt bodies remain in the frozen prompts file. Descriptions of missing prompt originals and assistant output are classified as extracted records only.

The Manim connector review includes a source-level finding about directory cleanup and concurrent renders. Each of the five skill documents matched its frozen SHA-256. Package checks record scoped static indicators; signature results from the frozen catalog apply only to the named skill documents. The recovered introduction for video 7qjpP7nDc0c is tracked in exceptions.json; only its linked publisher problem was closed.


### Checkpoint after batch 004

The frozen ledger contains 180 reviewed IDs and 42,100 open IDs. This batch covers 20 publisher feeds, 19 versioned author abstracts, five transcripts and two catalog IDs sharing one Bilibili connector review. Feed evidence describes the observed endpoint and sample entries. It does not close the linked articles. Paper findings are explicitly limited to the abstract. Two unreadable feed endpoints remain in exceptions.json. No fetched connector code was executed. The subsequent queue holds 1,764 IDs as of its recorded comparison revision.


### Checkpoint after batch 005

237 distinct frozen IDs reviewed and 42,043 open. The batch contains 40 spoken transcript interpretations and 17 publisher-linked IDs across five distinct upstream repositories. The Council guide resolves to a single Markdown skill with inline advisor roles. Three conflicting GitHub attributions remain in exceptions.json. The two skill packages have pinned raw originals, companion package links and document hashes. Prompt templates remain in the original documents, separate from the research findings. Package checks are static and do not certify runtime behavior or binary releases.

The comparison against main at 61fc8bba2e73579fb2b0eb9f48b4da71eef04394 found 1,781 distinct post-freeze IDs. Occurrence offsets in subsequent.json resolve at its own comparison revision.


### Checkpoint after batch 006

293 frozen IDs reviewed; 41,987 open. This batch reconciles host commands with publisher references, including changed command names and session/cloud differences. Eleven natural-language prompt shortcuts are assessed separately, with pointers to their stored text. Their status as executable commands is unverified. The gstack entries share one pinned package review; raw skill documents, invocation names and document digests are recorded separately. The two completed videos each have substantive speech. An unrelated title-only record stays open.

At source comparison c5123745a07c0eff5a08c8e6a2ccb8893cfe9474, the current inventory contains 1,781 post-freeze IDs. See subsequent.json for their occurrence revision.


### Checkpoint after batch 007

61 newly reviewed IDs: 42 frozen format descriptions, 17 versioned author abstracts and two extracted tool records traced from those papers to pinned publisher repositories. The format reviews use the stored descriptions and rebuild hints. They do not certify the original videos or count them as reviewed. Publisher reviews name runtime, data, integrity hashes and static-check limits. The PuMVR review independently checks row identifiers, image existence and gold answer positions across scripts.

The reviewed-ID union is 354 of 42,280, leaving 41,926 open. Main at 2c7c7eeb75b1ad9d434adee652bea07de7ac1fc4 is the verified batch 006 publication. The source inventory did not change since that comparison; subsequent.json retains 1,781 later IDs with locators at its recorded revision.

### Checkpoint after batch 008

Compared 712 quarantine entries with 672 deletion entries. The index identifies 670 exact one-to-one content matches at the freeze. Reviewed 75 distinct archived entries, including 12 prompt or interface text findings stored separately, and linked their 75 duplicate IDs. The remaining 595 pairs receive no completion credit from this mapping. Archive dispositions are preserved. Six publisher-linked IDs were reviewed across two pinned projects, including their source hashes, OS/runtime and data boundaries, and static-check limits.

The reviewed-ID union is 510 of 42,280, leaving 41,770 open. At fe7425da12e8718e346446b5e3af84c2ace941d8, the current inventory contains 1,842 subsequent IDs. No video was credited for reviewing extracted records.

### Checkpoint after batch 009

Read and analyzed 10 previously open video transcripts. Reviewed 43 distinct archived entries, including 30 prompt/text entries stored separately; 42 exact archival duplicates link to those findings. Four publisher IDs resolve to two pinned originals. Astral's original and license files contradict the ownership and licensing flags in the frozen uv tool row. The historical row is preserved.

Union of completed frozen IDs: 609 of 42,280, leaving 41,671 open. Title-only video cases remain separately recorded in exceptions.json. The intervening main commit changed only the ledger; subsequent.json retains 1,842 later IDs with their occurrence revision. No reviewed archive command was executed.

### Checkpoint after batch 010

Reviewed four spoken transcripts, 50 distinct archived entries and two publisher-linked Kronos IDs. Fifty exact archive duplicates point to the individual assessments. Prompt text has its own batch. The pinned inference example and predictor signature expose a reversed history slice and incompatible keywords in the extracted walkthrough. Publisher archive contents also distinguish a referenced CSV from a bundled dataset. Source and model code were inspected without execution.

The union contains 715 of 42,280 frozen IDs, with 41,565 open. Compared source inventory at 3d3261c6560c9cd53f42f48e4e184496ed9bc5f5; 1,867 later IDs currently present. Occurrence offsets in subsequent.json always resolve at its own comparison revision.

### Checkpoint after batch 011

Verified 43 additional frozen IDs on main: three spoken transcripts, 20 archived shell utility records and their 20 exact deletion aliases. Two publisher README blobs support the model benchmark and browser snapshot findings. No command or upstream code was executed. Archived statements about default command blocking lack configuration evidence. The union is 758 of 42,280, leaving 41,522 open. The subsequent queue retains its prior comparison revision.

### Checkpoint after batch 012

845 distinct frozen IDs reviewed; 41,435 open. Five new spoken transcripts, 41 archived command records and 41 exact deletion aliases. Ten Git and two npm command assessments cite publisher documentation. The frozen repository contains no tracked settings.json substantiating the archive's claims about default blocking and approval. No archived commands or publisher software were run. One speech/title disagreement over the product name is recorded as unresolved within its transcript assessment.

At b425d81ceb4ddb423d1737ec27c785d456af4fd6, the incremental social intake comparison adds 11 GitHub/YouTube IDs beyond the frozen scope and the 1,867 IDs in the previous queue. Resolve each occurrence in subsequent-deltas at its own compared_main revision. This partial comparison does not measure growth in other lanes.

### Checkpoint after batch 013

Reviewed 38 archived npm entries against publisher documentation and linked their 38 exact deletion aliases. Six additional video assessments cite spoken transcripts. The union is 927 of 42,280 frozen IDs, leaving 41,353 open. The source inventory at the start of this batch had no commits beyond batch 012; the previous subsequent queue and social delta retain their separate occurrence revisions.

Version-sensitive finding: `npm star` in the v10.9.4 manual marks a favorite. On static inspection of npm CLI 12.2.3 at `787f1520fa412e91a5792468f1c7f25b166867a6`, the same token uniquely abbreviates `start`, which can run the project start script. The plural `stars` does not resolve in that table. `outdate` resolves by prefix, while `run-script` is an explicit alias. Source checking covered the manuals, command registry, prefix resolver and dispatch path. No archived command or upstream code was executed and no application settings or package-wide malware clearance is inferred.

### Checkpoint after batch 014

988 of 42,280 distinct frozen IDs reviewed, 41,292 open. Added 27 archive findings (including ten prompt, UI or comment records in a separate file), 27 exact deletion aliases, two spoken transcripts and five publisher-linked IDs. The publisher reviews distinguish the historical standalone stitch-design skill from the later plugin. Each named skill document has a versioned original, companion folder and SHA-256. The React validator checks selected TSX syntax; it cannot establish visual fidelity. Both linked Bash asset helpers write to local paths and follow redirects. Static source checks only. This batch added ledger files only; later-source offsets retain their existing comparison revisions.

### Checkpoint after batch 015

1,012 of 42,280 frozen IDs reviewed, 41,268 open. This batch adds 17 substantive transcript interpretations and seven publisher-linked IDs across four distinct repositories. GitHub numeric IDs confirm the historical Career Ops and Goose redirects. A similar unresolved Career Ops spelling and a code-graph clip that ends before the promised demonstration remain in exceptions.json. The survey prompt has its own transcript offsets and no separate completion credit. Publisher checks inspected source and manifests without executing third-party code. The later social queue adds two distinct IDs as of bf4d08055c85717d4a8245b27890a9b470338e2e; other acquisition lanes were not recounted in this comparison.

### Checkpoint after batch 016

1,065 of 42,280 distinct frozen IDs reviewed, leaving 41,215 open. Six spoken transcripts, 23 archive findings, 23 exact deletion aliases and one publisher-linked skill. Display text is recorded separately from commands, and two Cowork prompt spans point back to the original transcript. The single-document hashes match the frozen publisher index for all three Anthropic packages. A tar-header inspection of the web artifact builder's companion archive found 49 members, including 45 regular files, with zero links or absolute/parent-traversing member names. No package code ran. No video coverage credit was taken for reviewing extracted status labels. Between batch 015 and the comparison head c81fc1944a641717c458cba9dedde51cbf1c172b, only catch_up.json and data_guard.json changed; no later IDs were appended in this batch.

### Checkpoint after batch 017

1,131 of 42,280 distinct frozen IDs reviewed, 41,149 open. Added 31 archive interpretations, 30 exact deletion aliases, one transcript interpretation and four publisher-linked IDs for a single Graphify project. Graphify's distribution name differs from its CLI name. The archived HTML export token also differs from the publisher manual. The Flask video remains open for the missing demonstration. The post-freeze comparison is recorded separately in subsequent/017-comparison.json for ID reconciliation.

### Checkpoint after batch 018

1,149 of 42,280 frozen IDs reviewed, leaving 41,131 open. Added 15 transcript analyses and three publisher-linked records. The frozen Recall tool homepage points to a meeting-recording API. Video screen evidence and publisher distribution links instead identify recall.it and its Chrome extension. Prompt provenance is stored separately without duplicate credit. Three incomplete or gated sources remain open. Subsequent queue comparison from batch 017 still requires ID reconciliation.

### Checkpoint after batch 019

1,165 of 42,280 frozen IDs reviewed, 41,115 open. Sixteen research papers were analyzed using indexed paper passages and linked to all frozen feed occurrences. Paper findings are literature assessments; the experiments were not reproduced. Two additional papers have insufficient accessible text and remain open. The social intake comparison from cc95f465537d32ec29946ddcbb4dad23dfe65946 to dd798ba7afead9ee76b7ce418bf63451babb9384 adds 13 subsequent IDs and matches 11 further appearances to frozen subjects. Other post-freeze lanes retain their previous checkpoints.

### Checkpoint after batch 020

1,222 of 42,280 frozen IDs reviewed; 41,058 open. Added 27 archive interpretations (six interface, prompt or comment texts), 27 matching deletion aliases and three publisher-linked Supertonic records. The historical repository is archived. The frozen speech connector's Bark repository and MCP setup conflict with the publisher's local HTTP service. Static inspection covered the pinned Python example only. The video is open because the stored transcript is its description. Later-source lanes retain their existing comparison checkpoints.

### Checkpoint after batch 021

1,295 of 42,280 frozen IDs reviewed, 40,985 open. Added 35 archive assessments, 35 exact deletion aliases and three publisher records. The captured browser skill is a discovery stub; its effective instructions depend on the installed CLI version. A description-only comparison video and two unresolved product names remain open. No additional video or later-source credit. External source observations are pinned to publisher commit c38b566281fcf37b822d90c7af985c10d5ee544e.

### Checkpoint after batch 022

1,315 of 42,280 frozen IDs reviewed, 40,965 open. Added 19 spoken transcript analyses and the publisher repository linked by the Awesome Skills clip. Three prompt spans are stored separately without extra completion credit. Two sources with insufficient evidence remain open. The catalog installer review is static and does not extend to individual skills. Subsequent intake lanes retain their previous comparison checkpoints.

### Checkpoint after batch 023

1,353 of 42,280 frozen IDs reviewed, 40,927 open. Added 36 assessments of actual stored prompt bodies, covering 33 source video IDs, and two AgentCash publisher-linked records. Each prompt refers to its separate frozen text and records the exact-string comparison with available source fields. Those fields were descriptions or titles, so no original spoken wording or video completion was credited. AgentCash's onboarding Markdown, core skill and desktop MCP bundle are distinct artifacts. The social intake endpoint comparison with dd798ba7afead9ee76b7ce418bf63451babb9384 queued 239 later IDs and matched 13 frozen IDs. It covers additions visible at the compared revisions; intermediate arrivals and other lanes have separate coverage.

### Checkpoint after batch 024

1,432 of 42,280 frozen IDs reviewed, 40,848 open. Added 38 archive findings, 38 exact deletion aliases and 3 publisher records. Image directions and user requests are stored separately from commands. The historical Emil Kowalski repository spelling redirects to the plural name. Four Claude domain plugin IDs resolve in the publisher manifest; Gemini uses its own local index. The two description-only source checks produced no video credit. No post-freeze source differences appeared in the comparison from batch 023 to the starting main revision 1ef60d197eeef970e6ef13b1a4dc5e526e6072af.

### Checkpoint after batch 025

1498 of 42280 frozen IDs reconciled; 40782 open. Batch 025 adds 32 archive interpretations, 32 exact archive aliases and two ClickUp publisher records. No videos closed. Archive labels document possible capabilities; historical wrapper bindings and actual execution remain unverified.

### Checkpoint after batch 026

1522 of 42280 frozen IDs reconciled; 40758 open. Reviewed 24 previously untouched prompt records against their frozen text. Three apparent prompts are agent interview or approval messages. One truncated clip handoff remains open in `exceptions/026-fragment.json`. No video or executable was evaluated in this batch.

### Checkpoint after batch 027

1534 of 42280 frozen IDs reconciled; 40746 open. Twelve video findings cite stored caption text. Five incomplete captions remain open in `exceptions/027-captions.json`. The subsequent queue records 24 later catalog keys and 18 updated video files already represented in the frozen scope.

### Checkpoint after batch 028

1572 of 42280 frozen IDs reconciled; 40708 open. Batch 028 analyzes 38 previously untreated extracted records. Nine cruise-search records belong to one video and describe scenario choices; no itineraries were researched or videos credited. Four incomplete prompt records remain open in `exceptions/028-prompt-fragments.json`. The starting main revision matches the previous checkpoint.

### Checkpoint after batch 029

1618 of 42280 frozen IDs reconciled; 40662 open. 42 prompt texts reviewed and four Higgsfield catalog IDs reconciled to the platform and its hosted MCP connector. No generation calls, video completions or package scans. Subsequent catalog changes are recorded separately in `subsequent/029-changes.json`.

### Checkpoint after batch 030

1658 of 42280 frozen IDs reconciled at the record level; 40622 open. Reviewed 40 audio effect prompt texts. A separate attribution exception covers 136 music prompt IDs linked to one harness-engineering video, including the 40 reviewed texts. No caption was available to corroborate attribution and no video or plugin was credited. No source changes since batch 029 at the starting main revision.

### Checkpoint after batch 031

1754 of 42280 frozen IDs reconciled at record level; 40526 open. Reviewed the remaining 96 music prompt texts in the 136-record attribution exception, including 32 pedal variants linked to their base effect where the wording matches. The source attribution is still open for all 136; no video, installed device or runtime outcome credited. No later source changes at the starting main revision.

### Checkpoint after batch 032

1789 of 42280 frozen IDs reconciled; 40491 open. 31 prompt records and four skill/command aliases reviewed. Six records across three lanes resolve to two gstack plan-review skills. Original manifest blobs are pinned. One recruiter-prompt paraphrase stays open. No parent video or runtime verification credit.

### Checkpoint after batch 033

1812 of 42280 frozen IDs reconciled; 40468 open. Reviewed 23 catalog records against 21 distinct publisher blobs across gstack and Superpowers. The benchmark row describes performance regression testing upstream. The historical investigate command remains open. No software executed or videos credited. Main had no source changes since batch 032 at run start.

### Checkpoint after batch 034

1841 of 42280 frozen IDs reconciled; 40439 open. Reviewed 23 prompt texts and six publisher-linked records covering Flask, Pygame, Landingsite.ai and Google Finance. Six incomplete prompt fragments remain open. No parent videos or runtime tests credited. No later source changes at the starting main revision.

### Checkpoint after batch 035

1876 of 42280 frozen IDs reconciled; 40404 open. 27 prompt texts and 8 publisher-linked records reviewed. Apollo prospect search and enrichment are separate stages, and Instantly enrollment is distinct from delivery. Two JavaScript package manifests were checked against pinned publisher revisions. No live leads collected, campaigns launched or parent videos credited. Starting main matched batch 034.

### Checkpoint after batch 036

1905 of 42280 frozen IDs reconciled; 40375 open. Reviewed 29 previously untouched prompt records, comparing both catalog copies. One incomplete music-app record remains open. The Magic MCP prompt contains a credential-shaped literal; this batch redacts it. Two publisher files were hashed. No parent videos or runtime checks credited. Starting main matched batch 035.

### Checkpoint after batch 037

1943 of 42280 frozen IDs reconciled; 40337 open. Reviewed 33 prompt texts and five catalog/repository records across three publisher originals. Recorded text-only security checks on pinned README blobs. All 15 parent video IDs remain open: the frozen transcript fields contain title or description fallbacks. Three example prompts point to a legal-services video whose description does not corroborate them. The oMLX Apex variant remains unresolved. No subsequent source changes at run start.

### Checkpoint after batch 038

1966 of 42280 frozen IDs reconciled; 40314 open. Reviewed 23 new IDs across 17 distinct publisher repositories. Pinned all 17 README blobs and statically checked 14 additional build or dependency files. The app-store attribution to A2A and other unverified catalog artifacts remain open. Recovered the Reactive Resume publisher redirect. No parent video credited. Starting main matched batch 037.

### Checkpoint after batch 039

1995 of 42280 frozen IDs reconciled; 40285 open. Reviewed 29 previously untouched prompt records. Compared five storytelling and CRM records with two already credited video transcripts; no duplicate video credit. Three incomplete prompts remain open. Queued changes between batch 038 and the starting main revision separately, including 19 added catalog keys and 18 processed-source updates containing title or description fallbacks.

### Checkpoint after batch 040

2037 of 42280 frozen IDs reconciled; 40243 open. Reviewed 38 prompt texts and four catalog identifiers for a single publisher artifact, Humanizer. Pinned and hashed the upstream skill manifest. Three incomplete records remain open. No video or software execution credited. Starting main matched batch 039.

### Checkpoint after batch 041

2088 of 42280 frozen IDs reconciled; 40192 open. Reviewed 45 prompt texts and 6 frozen publisher-linked records. Two incomplete templates remain open; no parent videos credited. Queued nine later publisher-index entries and three pending video paths separately. Static publisher checks cover the pinned README files only.

### Checkpoint after batch 042

2131 of 42280 frozen IDs reconciled; 40149 open. Reviewed 41 prompt IDs including one cross-video duplicate linked to batch 036, and two records for the same advertising plugin. The original publisher manifest identifies the supported plugin installation; the catalog MCP setup remains unverified. Two truncated records remain open. No video or install credited. Starting main matched batch 041.

### Checkpoint after batch 043

2167 of 42280 frozen IDs reconciled; 40113 open. Reviewed 36 distinct frozen IDs across 19 publisher repositories; includes 17 linked tool and connector records. Static checks cover 19 README files and 18 additional manifests. 16 skill attributions remain open. Recorded 88 later catalog row additions, six removed keys and 42 changed pending-video paths separately; no video analysis credited.

### Checkpoint after batch 044

2205 of 42280 frozen IDs reconciled; 40075 open. Reviewed 33 prompt records and five software records across two publisher repositories. Linked duplicate globe wording and recovered the full Tiltit text from the prompt catalog. One truncated robot brief remains open. Recorded 144 distinct new feed URLs across four views and a changed channel suggestion separately. No parent videos or runtime outcomes credited.

### Checkpoint after batch 045

2253 of 42280 frozen IDs reconciled; 40027 open. Reviewed 46 prompt records and two Blotato records. Confirmed the publisher endpoint and alternative authentication modes. Two label-only records remain open. Captured three added and 68 removed URLs in later social intake separately; no parent video or publication credited.

### Checkpoint after batch 046

2294 of 42280 frozen IDs reconciled; 39986 open. Reviewed 37 prompt records, three video transcripts and Lottie Creator. Five incomplete records remain open. Three newly cataloged skills are in subsequent intake. Video credit belongs only to the individual analyses, not to transcript acquisition. No executable scanned or run.

### Checkpoint after batch 047

2343 of 42280 frozen IDs reconciled; 39937 open. Reviewed five frozen video transcripts and 44 prompt records. The graph demo identifies Flask only as the sample repository. Five incomplete or paraphrased prompts remain open. Starting main matched batch 046; no subsequent additions in that interval. All evidence paths for this batch resolve at the frozen revision.

### Checkpoint after batch 048

2357 of 42280 frozen IDs reconciled; 39923 open. Reviewed 14 author abstracts, matching web feed and monthly digest occurrences by arXiv ID. Recovered the Muon abstract through the HTML paper. 52 other primary sources remain open after alternate lookup. No experiments reproduced, software downloaded or scans performed. Starting main matched batch 047; no intervening additions.

### Checkpoint after batch 049

2392 of 42280 frozen IDs reconciled; 39888 open. Reviewed 18 design publisher READMEs, linking 17 previously open repository IDs to those findings. Recovered RetroUI through its renamed repository. Two IDs for one inaccessible portfolio remain open. Static checks cover only the listed text files. Subsequent changes include 301 added element-index IDs and 84 added social URLs. The 39 changed pending video records supplied no transcript flagged as such and received no credit.

### Checkpoint after batch 050

2422 of 42280 frozen IDs reconciled; 39858 open. Reviewed 12 publisher repositories, linked eight tool records, and analyzed ten prompt records. Verified FastAPI and Uvicorn repository redirects and the retirement of the Logfire STDIO MCP server. The conflicting Pydantic AI catalog record, an unavailable repository, and six truncated prompts remain open. Text inspection only. Starting main matched batch 049; no intervening intake.

### Checkpoint after batch 051

2451 of 42280 frozen IDs reconciled; 39829 open. Reviewed 17 publisher repositories and the official Vercel MCP setup guide, linking 11 related tool IDs. The frozen Vercel connector command invokes the deployment CLI; the publisher documents a remote MCP endpoint. Recorded intervening catalog and screen URL changes separately. Of 57 changed video files, 51 held descriptions and six title-only entries; none counted as video analysis. Static checks cover named text files only.

### Checkpoint after batch 052

2475 of 42280 frozen IDs reconciled; 39805 open. Reviewed 19 publisher repositories and linked five additional tool IDs. Retrieved three Remotion skill files and separated an example prompt from the findings. Recovered the DALL·E 2 preview system card and the Structured Outputs samples publisher. Text inspection only; no transcription, upload or installation credited. Starting main matched batch 051; no intervening additions.

### Checkpoint after batch 053

2509 of 42280 frozen IDs reconciled; 39771 open. Reviewed 16 repository IDs, ten tool records and eight connector records. Three connector analyses use additional publisher READMEs. Recorded differences in package identity, transport and read/write scope. Static checks cover named files only. Starting main matched batch 052; no intervening additions.

### Checkpoint after batch 054

2535 of 42280 frozen IDs reconciled; 39745 open. Reviewed 14 publisher repositories, ten tool records and 2 additional historical repository IDs. Verified the CrewAI Tools successor manifest and Dagster skill file, and recorded the Langfuse MCP replacement. The historical W&B client source remains open. Recorded subsequent file changes separately. No software executed or video credited.

### Checkpoint after batch 055

2575 of 42280 frozen IDs reconciled; 39705 open. Reviewed 40 previously untouched extracted tips on software development and prompting. Each row preserves the frozen text, locator and interpretation. Unsupported numeric learning claims and authorship heuristics are identified. The OpenAI publisher guides corroborate the schema and evaluation distinctions cited in individual records. Text-only analysis: no upstream software, installation, executable scan, video or prompt original credited. These general records specify no required OS. No intervening intake since batch 054.

### Checkpoint after batch 056

2633 of 42280 frozen IDs reconciled; 39647 open. Analyzed 48 agent-workflow tips and 10 related records from four other groups, linking each overlap to its corresponding agent tip. These are distinct historical records, not 58 independent techniques. Evidence and interpretation are separate. No OS or executable artifact is specified for these text records; malware scanning does not apply to an installation here. Data reviewed consists of frozen catalog text and the cited publisher guide. No video, software package, prompt original or benchmark result credited. Starting main matched batch 055; no intervening intake.

### Checkpoint after batch 057

2675 of 42280 frozen IDs reconciled; 39605 open. Reviewed 39 ChatGPT and three NotebookLM extracted tips. Linked shorthand variants and prior related records; literal prompt fragments are separate fields. The publisher documents transcript-only ingestion of captioned public videos. Whole-playlist ingestion is unsubstantiated in the cited guide. Four ChatGPT data-control claims are qualified against publisher documentation. Source materials were text only; no installer, malware scan, user-data upload, account change, video analysis or platform test was involved. Starting main matched batch 056; no intervening intake.

### Checkpoint after batch 058

2719 of 42280 frozen IDs reconciled; 39561 open. Reviewed 44 Claude Code practice records. Ten findings cite six publisher guides; other findings assess the historical advice and its evidentiary limits. Linked overlapping records, preserved literal prompt examples separately, and qualified the claims about billing, eager instruction imports, side questions, worktrees and rewind. Source materials were text only. No installation or executable malware scan, OS compatibility test, user-data transfer or video analysis was credited. Starting main matched batch 057; no intervening intake.

### Checkpoint after batch 059

2760 of 42280 frozen IDs reconciled; 39520 open. Reviewed 41 previously untouched Claude tips. Twelve findings reference publisher guides covering connector access, files, usage, personalization, project knowledge, skills and artifacts. Preserved six prompt cues separately, and linked related reviews across groups. The Viralo mention supplies no verified service endpoint; the finding credits only review of the extracted tip. The reviewed inputs were catalog text and documentation. No executable artifact was installed or scanned, OS compatibility tested, private records transferred or videos credited. Starting main matched batch 058; no intervening intake.

### Checkpoint after batch 060

2795 of 42280 frozen IDs reconciled; 39485 open. Analyzed 35 extracted records. Identified the retirement of hosted Opal, located the publisher's Picsart generation endpoint, and reconciled three overlapping Adobe extension tips. Checked publisher documentation, without executing or scanning an installer. Later catalog changes are in subsequent/060-changes.json. The 18 updated video records expose 16 descriptions and two titles in their transcript fields. No video credited.

### Checkpoint after batch 061

2837 of 42280 frozen IDs reconciled; 39443 open. Reviewed three newly readable English transcripts for existing frozen videos and 39 untouched format records. The three videos cover agent tool interfaces, Chrome-based job search, and project/connector/personalization setup. Historical format reviews preserve the extracted description and reconstruction hint; their linked videos receive no credit from that text. Linked overlapping format variants and separated the spoken job-search prompt and the extracted summarization template. Text-only review; no software installation, executable scan or live account action. Seven publisher entries added to the index since the last run are recorded separately alongside the transcript refresh.

### Checkpoint after batch 062

2882 of 42280 frozen IDs reconciled; 39398 open. Analyzed three previously uncredited frozen video transcripts, 38 format records and four historical tool/connector identities referring to one publisher. The creator's description resolves Viralo to Virlo, and publisher documentation resolves the MCP endpoint left open in batch 059. One linked prompt collection remains unreadable; its missing texts receive no credit. Recorded intervening catalog and video changes separately. Of the 41 changed pending video files, 37 contained descriptions and four titles in their transcript fields; none of those changes earned video credit. Documentation review only for the connector.

### Checkpoint after batch 063

2919 of 42280 frozen IDs reconciled; 39361 open. Reviewed 36 untouched format records and one complete English transcript from Dan Martell. The review separates a spoken refinement prompt, framing terms and form labels from the analyst’s findings. Compared the Claude configuration and skill documentation patterns with publisher references. Historical layout descriptions do not establish operational integrations. Subsequent feed and extracted catalog candidates are in subsequent/063-changes.json. No executable was obtained or scanned, and no OS compatibility test was run.

### Checkpoint after batch 064

2965 of 42280 frozen IDs reconciled; 39315 open. Reviewed 45 historical format records and one previously uncredited Dan Martell transcript. All four book segments were readable; the final promotional sentence is clipped. The review distinguishes measurable bottlenecks, time audits and preparation routines from anecdotal income claims. Verified the platform and data notes for ChatGPT custom instructions against publisher documentation. No executable scan or OS test. Later social candidates and intervening catalog changes are recorded in subsequent/064-changes.json.

### Checkpoint after batch 065

3010 of 42280 frozen IDs reconciled; 39270 open. Analyzed 41 historical formats, one AI Master transcript and three Playwright MCP aliases referring to one publisher implementation. Identified Chrome DevTools commentary attached to the wrong tool. Verified three publisher blobs and documented package hooks, build-time download, platforms and browser profile data. No artifact execution or antivirus clearance. The spoken four-part landing-page brief is stored separately. Starting main matched the preceding research commit; no intervening intake.

### Checkpoint after batch 066

3063 of 42280 frozen IDs reconciled; 39217 open. Analyzed 47 format records, one spoken transcript and five tool/connector records. The creator’s explicit Manus link corrects a Manifold AI transcription and catalog attribution for this video. Isolated eight spoken prompt examples and the calendar-audit prompt in the description. Checked publisher documentation for Wide Research, Gmail, Google Calendar and Telegram. No live account or executable inspected. All 40 intervening pending-video updates supplied fallback text (37 descriptions, three titles); these artifacts received zero analysis credit. See exceptions/066-video-refresh.json and subsequent/066-changes.json.

### Checkpoint after batch 067

3107 of 42280 frozen IDs reconciled; 39173 open. Reviewed 42 historical formats, the Richard Yu Base44 transcript and its tool record. The demo requests a placeholder checkout button, contradicting a stronger catalog description. Traced four spoken prompts to exact transcript offsets, flagged inconsistent annual pricing and unsourced generated social proof. Checked publisher payment guidance and Claude Code hook documentation. No live payment, executable scan or OS test. Starting main matched batch 066; no intervening intake.

### Checkpoint after batch 068

3155 of 42280 frozen IDs reconciled; 39125 open. Reviewed ten author abstracts from frozen research links and 38 catalog format entries. Recorded the actual evidence surface separately from each canonical paper URL; nine direct-access failures were recovered through mirrored abstracts. Abstract-level findings do not certify full-text review or reproduction. The local-first chat record permits external inference in its own rebuild hint, and the compositing record reverses the effect of a transparent upper layer. No video or installation credited. Since 067 only timestamps in catch_up.json and data_guard.json changed through 4bb18adff7a8bb7d9f69cfe28d165ed0cc7ec100; no new intake identifiers.

### Checkpoint after batch 069

3203 of 42280 frozen IDs reconciled; 39077 open. Reviewed 46 historical formats and two frozen LibreChat identities sharing one verified upstream. Compared the historical redirect, manifest and Compose file, with pinned blob identifiers. Flagged an inverted completion condition in a catalog loop diagram. No runtime, platform test, antivirus scan or video credit. Eight added social URLs and twelve publisher-index entries are preserved in subsequent/069-changes.json.

### Checkpoint after batch 070

3249 of 42280 frozen IDs reconciled; 39031 open. Reviewed 46 extracted format descriptions across 92 catalog locations. Distinguished a reusable prompt outline from a quoted pitch-deck rebuild example. Checked React Flow terminology and W3C PDF reading-order guidance. No new video or software installation credit. Subsequent intake and outstanding delta checks are in subsequent/070-changes.json.

### Checkpoint after batch 071

3304 of 42280 frozen IDs reconciled; 38976 open. Reviewed 48 historical formats and seven identities from the same Obsidian skills upstream. The historical MCP connector setup conflicts with the publisher’s plugin instructions. Four individual skill documents checked at a pinned revision. Five format records cross-checked against transcript text without new video credit. Static document indicator checks only; no package antivirus verdict or OS execution. Concurrent catalog updates are checkpointed in subsequent/071-changes.json. Earlier subsequent-queue identity checks remain open.

### Checkpoint after batch 072

3350 of 42280 frozen IDs reconciled; 38930 open. Reviewed 29 extracted formats and 17 catalog/repository identities across eight publisher projects. The GittyBurstein renderer sends diagram text to a public endpoint by default with certificate verification disabled. The MarkItDown MCP implementation exposes one conversion tool. Recorded the canonical Mermaid prompt location separately. Three IDs remain open in exceptions/072-publishers.json. No video, execution or antivirus credit. The subsequent queue lists endpoint changes through f1d07a1e516bc36f7ff92bbed8f0da10837348ac, including outstanding checks on large catalogs and intermediate revisions.

### Checkpoint after batch 073

3389 of 42280 frozen IDs reconciled; 38891 open. Analyzed 39 extracted prompt records using the frozen prompt bodies, including two punctuation variants, a nested implementation brief, generated briefs, promotional narration and a two-turn room redesign. Preserved exact text pointers and UTF-8 SHA-256 values separately from interpretation. Eight incomplete records remain open. Compared the brand-specific frontend-design text with Anthropic’s distinct, hash-verified document. No new video, package scan or OS credit. Starting main matched batch 072; no intervening intake.

### Checkpoint after batch 074

3424 of 42280 frozen IDs reconciled; 38856 open. Reviewed 33 archived tips and two TimesFM identities. Compared the Turing-test claim with the authors’ abstract and checked the Expo and Ollama documentation. Eight claims remain open for missing primary evidence. All 36 changed video files belong to frozen IDs and carry titles or descriptions, with zero transcript or video analysis credit in this batch. Subsequent intake and outstanding large-file checks are in subsequent/074-changes.json. Package-wide malware and OS testing remain outstanding.

### Checkpoint after batch 075

3448 of 42280 frozen IDs reconciled; 38832 open. Reviewed 24 research-feed works from accessible author abstract passages, recording the page used and separating reported results from interpretation. Joined duplicate feed locations by arXiv ID. PaperFormalizer links to a publisher repository outside frozen membership; its pinned skill, digest, data handling and reported platform checks are in subsequent/075-paperformalizer.json. No new video, software execution or package-wide scan credit. Starting main matched batch 074.

### Checkpoint after batch 076

3469 of 42280 frozen IDs reconciled; 38811 open. Read 21 previously untouched archived prompt bodies. Three component records point back to the composite lead-generation request. No video, execution or software readiness credit. The separate playlist snapshot contains 55 distinct IDs from 100 exported rows, with no frozen video overlap.

### Checkpoint after batch 077

3499 of 42280 frozen IDs reconciled; 38781 open. Reviewed 30 previously untouched format records using their frozen descriptions and rebuild hints. Findings separate reusable structure from missing state, accessibility, provenance and failure contracts; no visual reconstruction or source-video credit. The Snowflake format was checked against Twitter's pinned implementation: its 10-bit machine field is split into 5 datacenter and 5 worker bits. The 31-file pinned package, exact entry-point digest, data and OS limits are recorded in subsequent/077-snowflake-publisher.json with zero additional frozen-analysis credit. Static review found an HTTP curl bootstrap in sbt and Ruby eval in a log parser; ClamAV was unavailable and no code was executed. The repaired playlist monitor completed successfully across 88 pages: 4266 accessible rows reduced to 2200 current unique IDs, with 2066 duplicate occurrences, 82 deleted and 11 private entries. The cumulative subsequent set now contains 2247 unique IDs, including four frozen overlaps. Missing entries keep zero analysis credit, and each page uses up to four transient HTTP retries with exponential backoff.

### Checkpoint after batch 078

3530 of 42280 frozen IDs reconciled; 38750 open. Reviewed 30 previously untouched interface and workflow format records from their frozen descriptions and rebuild hints, recording concrete state, provenance, accessibility, permission and failure requirements without claiming source-video or runtime inspection. Resolved the frozen Mermaid Diagram Rendering row against mermaid-js/mermaid at revision 07a4df85aabd3a72b192095706fdc4f9eeb6602c: exact public entry bytes, manifest identity and the 28,895,939-byte package digest are saved in the batch. The row is a JavaScript library/tool discovery rather than a ready publisher skill because no publisher SKILL.md was established. Static pattern review covered 17,077 package files; representative eval, child-process, command and lifecycle indicators are reported, ClamAV was unavailable, and nothing was executed. Prompt text is absent rather than inferred. Starting ledger matched batch 077.

### Checkpoint after batch 079

3564 of 42280 frozen IDs reconciled; 38716 open. Reviewed 30 untouched AI interface and workflow formats from their frozen descriptions and rebuild hints, separating visual patterns from required state, permissions, provenance, privacy and acceptance checks. Four frozen Banana Claude identities were deduplicated onto one publisher review. AgriciDaniel/banana-claude at 08e329b37dae396fc869c10d3494c5950d1d61c2 contains a 17,777-byte publisher SKILL.md, a separate MCP manifest and Python implementation, all with revision-pinned raw URLs and SHA-256 digests, plus a 6,462,942-byte package digest. The frozen connector's no-key setup is contradicted by the publisher manifest, which injects GEMINI_API_KEY. Publisher documentation reports Linux and macOS support, WSL for Windows, short-lived local approval state, approved transfer of prompts/assets to Google, and local image/sidecar output. Static review covered all 68 package files; no code ran and ClamAV was unavailable. Prompt compilation stays inside the skill package and was not copied into the prompt catalogue. Starting ledger matched batch 078.

### Checkpoint after batch 080

3594 of 42280 frozen IDs reconciled; 38686 open. Reviewed 30 previously untouched format records from their frozen descriptions and rebuild hints. Findings specify concrete state, provenance, permissions, accessibility, evidence and acceptance requirements without claiming source-video viewing, visual reconstruction or runtime inspection. The multi-agent attack-flow record was retained only as a defensive threat model; its bypass-oriented rebuild hint was not operationalized. No video, executable, publisher-readiness or malware-scan credit was added. The monitored playlist remains subsequent intake with deduplication by video ID, inaccessible-entry accounting and retry handling, and receives zero frozen-analysis credit. Starting ledger matched batch 079.

### Checkpoint after batch 081

3624 of 42280 frozen IDs reconciled; 38656 open. Reviewed 30 untouched terminal, workflow, media and architecture format records from their frozen descriptions and rebuild hints. Findings add executable state, permission, provenance, failure, accessibility and acceptance requirements without claiming source-video, visual reconstruction or runtime inspection. The generic AI-skill rows remain prompt-like formats rather than source-ready skills because no exact publisher package or implementation is established. No video, publisher-readiness, executable or malware-scan credit was added. The last complete playlist snapshot remains the subsequent source of truth: 88 pages, 4266 accessible rows, 2200 current unique IDs, 2247 cumulative seen IDs, 2066 duplicate occurrences, 93 inaccessible entries and four frozen overlaps, with four transient retries per page and zero analysis credit. It was preserved rather than replaced because this execution environment did not expose the configured YouTube API credential. Starting ledger matched batch 080.

### Checkpoint after batch 082

3654 of 42280 frozen IDs reconciled; 38626 open. Reviewed 30 untouched interface, comparison, accessibility, telemetry and multi-agent format records from the frozen descriptions and rebuild hints. Findings distinguish presentation from executable contracts and require provenance, authoritative state, permissions, failure handling, accessibility and acceptance evidence. The Council and swarm diagrams do not receive independence or correctness credit from persona or topology alone; the universal-cable row remains a product concept pending a real specification and interoperability evidence. No source-video, publisher-readiness, executable, OS or malware-scan credit was added. The complete playlist snapshot remains preserved as subsequent intake with per-video deduplication, inaccessible-entry accounting and four transient retries per page; no configured YouTube credential was exposed for a safe refresh in this environment. Starting ledger matched batch 081.

### Checkpoint after batch 083

3684 of 42280 frozen IDs reconciled; 38596 open. Reviewed the remaining 30 untouched format records meeting the current evidence-length threshold, covering media, terminal, voice, document, pricing and workflow layouts. Findings separate visual patterns from executable behavior, source authority, rights, consent, permissions, accessibility, failure state and acceptance checks. The terminal-agent record is corrected not to require hidden chain-of-thought exposure: reviewable plans, tool calls, evidence and decisions are the appropriate audit surface. The Learning Pyramid retention percentages are flagged as unsupported until a traceable empirical source is established. No source-video, publisher-readiness, executable, OS or malware-scan credit was added. The previous complete playlist snapshot remains preserved with deduplication, inaccessible-entry accounting and retry metadata because the configured YouTube credential was not available for refresh. Starting ledger matched batch 082.

### Checkpoint after batch 084

3714 of 42280 frozen IDs reconciled; 38566 open. Reviewed 13 remaining short format records with substantive extracted text and 17 untouched frozen tips. Exact tip text and stable paths are preserved separately from analyst findings. Unsupported product and performance claims for GPT-5.6 variants, GPT-5.5, Claude Fable, Ultracode and WWDC vibe-coding remain unverified because the frozen tips supply no publisher revision or benchmark. Third-party npx and MCP recommendations do not receive readiness credit without pinned publisher packages, manifests, digests and scan scope. The Nano Banana tip is linked analytically to the publisher review in batch 079 rather than treated as a new Pro implementation. Stock scoring is constrained to sourced research assistance, not financial advice or trading authority. No source-video, new publisher-readiness, executable, OS or malware-scan credit was added. The prior complete playlist snapshot remains preserved with zero analysis credit because the configured YouTube credential was unavailable for refresh. Starting ledger matched batch 083.

### Checkpoint after batch 085

3744 of 42280 frozen IDs reconciled; 38536 open. Reviewed 30 untouched extracted tips, preserving exact frozen text and stable paths separately from analysis. Product, price and benchmark claims for Claude Fable, Qwen, DeepSeek, Claude Sonnet and other named modes remain unverified without dated publisher evidence and reproducible evaluation. Community skills, npx packages, SDKs, connector packs and browser MCP pairings receive no readiness credit without exact publisher bytes, manifests, digests, scopes, scan coverage, OS and data handling. High-privilege OS and browser automation is constrained by least privilege, previews, stop controls and action logs. The multi-agent security tip is retained as defense in depth, not proof that two filters prevent prompt injection. No source-video, new publisher-readiness, executable, OS or malware-scan credit was added. The complete playlist snapshot remains preserved with zero credit because no configured YouTube credential was available for refresh. Starting ledger matched batch 084.

### Checkpoint after batch 086

3774 of 42280 frozen IDs reconciled; 38506 open. Reviewed 30 untouched extracted tips about agents, skills, connectors, deployment, evaluation, outreach and automation, preserving exact frozen text and stable paths. Community skill and bundle counts, magic prompt keywords, model pricing and benchmark comparisons remain unverified without publisher revisions and reproducible evidence. The OpenClaw recommendation to copy a printed gateway token is corrected as a secret-handling weakness requiring protected storage, expiry and rotation. Browser, VPS, MCP, desktop and job-application automation is constrained by verified publisher source, least privilege, personal-data controls, human confirmation and durable action evidence. Evaluation realism is retained only with consent and safety boundaries. No source-video, publisher-readiness, executable, OS or malware-scan credit was added. The last complete playlist snapshot remains preserved with zero credit because no configured YouTube credential was available for refresh. Starting ledger matched batch 085.

### Checkpoint after batch 087

3804 of 42280 frozen IDs reconciled; 38476 open. Reviewed 30 untouched extracted tips covering remote and local execution, connectors, research, pricing, benchmarks, data and automation. Exact frozen text and stable paths are preserved separately from findings. The frozen corpus contains conflicting Anthropic Academy course counts, so both remain unverified pending a dated publisher catalogue. Claims of complete local privacy, no API cost, near-zero debugging, model superiority and large routing savings are rejected without exact implementations and reproducible evidence. Remote computer control, inbox drafting, accounting writes and cross-agent plugins require verified publisher components, least privilege, secret and data-flow review, human confirmation and audit trails. Chrome DevTools auth headers are explicitly treated as secrets to redact, not model context. No source-video, publisher-readiness, executable, OS or malware-scan credit was added. The previous complete playlist snapshot remains preserved with zero credit because no configured YouTube credential was available for refresh. Starting ledger matched batch 086.


### Checkpoint after batch 088

3834 of 42280 frozen IDs reconciled; 38446 open. Reviewed 30 untouched extracted tips covering tools, skills, connectors, agents, browser access, design, marketing automation and model or benchmark claims, preserving exact frozen text and stable paths separately from analyst findings. Product availability, free-tier, model-quality, token-saving and package-count claims remain unverified without dated publisher evidence and reproducible evaluation. Named skills, repositories, extensions, MCP servers and connector chains receive no readiness credit until the original publisher implementation or SKILL.md plus package is revision-pinned, digested and reviewed for manifests, permissions, actual scan scope, OS support and data handling. Browser and multi-connector workflows are constrained by least privilege, secret and session isolation, previews, confirmation and durable action evidence; Meta Ads budget changes are financial writes requiring account and campaign confirmation, spend caps, approval, rollback and audit. No source-video, publisher-readiness, executable, OS or malware-scan credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 087.


### Checkpoint after batch 089

3864 of 42280 frozen IDs reconciled; 38416 open. Reviewed the final 14 untouched frozen extracted-tip IDs, plus three remaining substantive format records and 13 untouched extracted-tool records. All 444 frozen tip records now have analysis credit; this does not confer publisher-readiness on any named product, skill, connector or claim. Exact frozen text, record fields and stable paths are preserved separately from analyst findings. The Make, Perplexity and Lovable tool rows contain mismatched, unrelated or truncated descriptions and remain provenance-repair leads rather than product evidence. Price, quota, model, benchmark, integration and product-name claims remain unverified without dated first-party evidence. Permission bypass, phone channels, multi-device execution and self-improving systems are constrained by isolation, least privilege, explicit approval boundaries, deterministic tests, rollback and durable action evidence. No source-video, publisher-readiness, executable, OS or malware-scan credit was added; publisher readiness still requires exact implementation bytes or SKILL.md plus package, a revision-pinned direct URL, digest, manifests, actual scan scope, OS support and data handling. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 088.


### Checkpoint after batch 090

3894 of 42280 frozen IDs reconciled; 38386 open. Reviewed 30 untouched extracted-tool records while preserving exact frozen fields and stable paths separately from analyst findings. Several rows are provenance-contaminated: GPT Image 2 contains Codex text, Kimi contains a gateway description, Slack describes a three-service Claude workflow, and Midjourney, Sora and Seedance contain aggregator or promotional fragments. The alleged Anthropic Mythos, Fable 5 and Claude Opus 4.8 identities remain unsupported pending dated publisher evidence. Two cross-lane publisher links were strengthened without granting readiness: n8n is pinned to n8n-io/n8n at d046b0cbe52c39996f69cdb8d4665fb4663e6190 with verified README and package.json digests, while OpenCode is pinned to anomalyco/opencode at 22ab0613120d3078af7eac93359bffbf342b8afd with verified README and root-manifest digests and separated from the archived Go namesake. Actual scan scope was only two named files for each project; no dependencies, full implementation, binaries, AV, execution or runtime behavior were scanned, so readiness credit remains zero. OS and data boundaries are recorded with those partial reviews. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 089.


### Checkpoint after batch 091

3924 of 42280 frozen IDs reconciled; 38356 open. Reviewed 30 untouched extracted-tool records and preserved their exact frozen fields separately from findings. Three stable tool IDs now meet the source-readiness evidence rule at pinned publisher revisions: allenai/olmo-eval at 872751140597000cd69dabde541286343f1c6d3e, charlesdove977/UGC-Factory at ee59beb975d5488d4d73f0c9bae8a91785dc4cb9, and nextlevelbuilder/ui-ux-pro-max-skill at 11ca2b3bdd555649f278ee348c32a9302b24dcf1. Each exposes revision-pinned direct source and package URLs, digests, separated code, skill or prompt, manifest and data artifacts, actual static-scan scope, OS notes and data boundaries. Readiness means exact publisher material is retrievable for another agent, not that it is safe to execute: no dependency, AV, binary or runtime clearance was inferred. UGC Factory's installer deletes and replaces its target skill folder and its workflow sends brand, product, likeness and media data to configured generation services. olmo-eval has a broad provider, process-launch, sandbox and dataset surface and should run isolated. UI UX Pro Max recommendations still require rendered accessibility and RTL testing. Other records expose identity conflicts or contamination, including Antigravity aliases, alleged Mythos, Opus and Kimi model names, a Sonnet row describing a local-model gateway, and an Emergent row praising another tool. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 090.


### Checkpoint after batch 092

3954 of 42280 frozen IDs reconciled; 38326 open. Reviewed 30 untouched extracted-tool records with exact frozen fields and stable paths preserved separately from findings. Claude SEO now meets the source-readiness evidence rule at publisher revision b209a0976b2bf5b1363c537c2505a53c2680316f: the central SKILL.md, complete package, plugin and Python manifests, launchers, installers and license have revision-pinned direct URLs and digests. Static inspection covered 628 text files of 633 regular files; five image assets were skipped. The scan found broad network, process-launch, deletion and credential-related surfaces but did not install dependencies, use an AV database, launch a browser, call APIs or execute the plugin. Its site crawls, browser setup, optional paid services and indexing actions require authorized domains, credential isolation, cost gates and review before writes. Other records expose provenance or identity problems: Open Code may describe a model reseller rather than anomalyco OpenCode, Phygital+ contains a different multi-tool workflow, Mistral and Qwen conflate model families with tools, Taste and Odysseus still lack publisher package links, and Alexa, Claude, OmniRoute and Microsoft or Hermes claims remain unverified. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 091.


### Checkpoint after batch 093

3984 of 42280 frozen IDs reconciled; 38296 open. Reviewed 30 untouched extracted-tool records with exact frozen fields and stable occurrence paths preserved separately from findings. Four stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Chrome DevTools MCP at 8581652e14b9a69bf55d46e06c637c53846d6d64, OpenAI's Codex Plugin for Claude Code at db52e28f4d9ded852ab3942cea316258ae4ef346, Claude Council Skill at c1117f6fd7b5a8c1862ba2dd7c636bca299b53b8, and MoneyPrinterTurbo at b70e72ce8a2e1952e67de190d739acfdd39d8078. Each review exposes a revision-pinned source tree and archive URL, git-archive digest, direct raw URLs and SHA-256 digests for code, skill or prompt text and manifests, actual tracked-file scan scope, OS notes and data handling. Readiness means exact publisher material is retrievable for another agent, not safe execution. Static indicator inspection covered 443 of 449 Chrome files, all 63 Codex plugin files, all three Council files and 478 of 550 MoneyPrinterTurbo files; binaries and files over 1 MiB are explicitly excluded where present. No dependencies, AV database, browser, provider API, authentication flow or publisher code were executed. The batch also records multiple identity defects: WhisperFlow's evidence names other tools, GPT-5.4, GPT-5.5 and Claude Opus 4.6 reuse a DeepSeek passage, GPT points to conflicting video IDs and GLM text, Opus describes an Ollama workflow, and Open Cloud likely means OpenClaw. Hosted ad, browser, research and media systems remain non-ready without publisher packages, permissions and data-flow evidence. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 092.


### Checkpoint after batch 094

4014 of 42280 frozen IDs reconciled; 38266 open. Reviewed 30 untouched extracted-tool records with exact frozen fields and stable occurrence paths preserved separately from findings. Four stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Addy Osmani's agent-skills at 57d90c8b288b6d87787e6451f24af6e095ef4488, shadcn/improve at cac56e1ebd3c279aa9153616cfeac7b174ab90f9, Design Motion Principles at 4a9ca879f24a361f4dca4174fe2da0f67b5ddee3, and HandDraw Story Video at 13bd9dc3cf77c0144404d8db79d72a1e5075374e. Each review exposes revision-pinned source tree and archive URLs, git-archive and direct-file SHA-256 digests, separates skills and prompts from manifests, hooks and implementation code, and records actual static-scan scope, OS and data boundaries. Static inspection covered 289 regular text files plus one recorded symlink in agent-skills, all ten improve files, all 18 motion files, and 20 of 25 HandDraw files; five example images were excluded. No skill host, hook, validator, dependency, renderer, browser, model provider, AV engine or publisher code was executed. Readiness means exact publisher material is retrievable, not safe execution. Important boundaries include agent-skills commands and hooks acting through host permissions; improve optionally dispatching executor agents and publishing GitHub issues; motion audits reading project code, writing local HTML and opening a browser; and HandDraw optionally uploading reference images and prompts to an image provider. Other records remain non-ready: broad repositories or organization pages do not establish exact GLM, NVIDIA Eagle2, Azure MCP, Anthropic marketing or Superpowers artifacts; self-hosted or local labels for AppFlowy, LocalSend, Upscayl, GBrain and AnythingLLM do not prove that data stays local; and hosted analytics, chatbot, media and code-agent tools still need package-specific permissions and data-flow review. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 093.


### Checkpoint after batch 095

4044 of 42280 frozen IDs reconciled; 38236 open. Reviewed 30 untouched extracted-tool records covering MCP servers, agent frameworks, model runtimes, code agents and gateways, with exact frozen fields and stable occurrence paths preserved separately from findings. Four stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Bright Data MCP at 613bb8da7bf85b1872818a3417972d72707869fa, Exa MCP at 54b04a646d08d8b4d9ec7a480ff5333621ff9958, Firecrawl MCP Server at ed88354aa3724ce88b455f023f5e1920df9467b4, and Portkey Gateway 1.15.2 at 669825cbe89ee51569918b8f78a9db486fd69dd4. Each review exposes revision-pinned source tree and archive URLs, git-archive and direct-file SHA-256 digests, separates package, MCP and deployment manifests from skills and implementation code, and reports actual static-scan scope, OS and data handling. Static inspection covered 75 of 77 Bright Data files, 88 of 89 Exa files, 150 of 153 Firecrawl files and 726 of 766 Portkey files; skipped binary and large artifacts are explicit. No dependency, lockfile, container, browser, OAuth flow, provider request, billing operation, AV engine or publisher code was executed. Readiness means exact publisher material is retrievable, not safe operation. Bright Data and Firecrawl can navigate pages, type into forms, access paid datasets or consume credits; Exa receives search and research tasks and supports OAuth or API keys; Portkey routes prompts, responses and provider credentials and may retain local or remote logs. The batch also records identity conflicts: FastAPI MCP mixes the framework and adapter repositories, OpenAI Agents SDK is described as openai-python, browser-use points at Auto-GPT in one field, and Copilot Workspace points to obsolete preview documentation. Broad suites such as AWS MCP, Cloudflare MCP, modelcontextprotocol/servers and Microsoft MCP remain non-ready until exact subpackages and permissions are pinned. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 094.

### Checkpoint after batch 096

4074 of 42280 frozen IDs reconciled; 38206 open. Reviewed 30 untouched extracted-tool records spanning research agents, MCP servers, local and hosted model systems, media generation, databases and collaboration platforms, preserving exact frozen fields and stable occurrence paths separately from findings. Three stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Figma Context MCP / Framelink at c083d65c7e002923e7cb98f4e3bdafb105e90f6d, JADX AI MCP at e2275bfb47afbc9e6b7022a19e78456b1ff7f078, and MiniMax MCP at 2904f3333474cc020676b6c91676656bc4d03b3b. Their reviews expose revision-pinned tree, archive and direct raw URLs, git-archive and file SHA-256 digests, distinguish implementation code, package and registry manifests, configuration examples and the absence of SKILL.md or standalone prompt packages, and report actual static-scan scope, OS and data handling. Static inspection covered all 105 Figma text files, 50 of 65 JADX files and all 29 MiniMax files; 13 JADX binaries and two oversized files were excluded. No dependency, API call, private design, APK/JAR, voice sample, media generation, AV engine or publisher code was executed. Readiness means exact publisher material is retrievable, not safe operation. Figma can disclose private design metadata and images and includes a telemetry dependency; JADX exposes decompiled project data and write-capable routes through a local HTTP server; MiniMax sends prompts and media to a selected regional API and its demo configuration contains a credential-shaped example that must not be reused. The canonical Notion MCP repository was separately recorded as unreadable after anonymous clone requested credentials; its frozen row receives analysis credit but zero readiness and will be retried with backoff. The batch also records hard identity collisions for Headroom and LLM Guard, source/product mismatches for LiveKit Agents, and obsolete Copilot SDK/Sandboxes documentation. No source-video analysis credit was added. The complete prior playlist snapshot remains preserved with 4266 accessible rows, 2200 current unique video IDs, 93 inaccessible entries and zero analysis credit; no configured YouTube credential was available to refresh it. Starting ledger matched batch 095.

### Checkpoint after batch 097

4104 of 42280 frozen IDs reconciled; 38176 open. Reviewed 30 previously untouched extracted-tool records spanning media generation, local inference, accessibility concepts, voice and marketing automation, robotics, Earth observation and agent integrations, preserving exact frozen fields and stable occurrence paths separately from findings. Three stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Ollama at 41f5fe100f885aee7cf57b4b88292525d1e1739a, OpenMontage at d56b9ab8d55af571f53b13f74257dd8e2929bc74, and RevenueCat AI Toolkit at 1a5b21fe6831b25cb2cc1545de7abd639f8c6fa3. Each review exposes revision-pinned tree, archive and direct raw URLs, git-archive and file SHA-256 digests, separates implementation, manifests, skills, agent instructions and prompt examples, and reports actual scan scope, OS and data handling. Static inspection covered 1,856 of 1,928 Ollama files, 2,149 of 2,285 OpenMontage files and 151 of 154 RevenueCat files; skipped binaries and files over 1 MiB are explicit. No dependency, installer, model blob, renderer, provider API, OAuth flow, hosted MCP implementation, AV engine or publisher code was executed. Readiness means exact publisher material is retrievable, not safe operation. Ollama's frozen offline-only description is configuration-dependent because the pinned revision also contains cloud inference, web-search and web-fetch paths. OpenMontage's zero-key path still downloads open media and dependencies, while optional providers upload prompts and media and may incur cost. RevenueCat's plugin package exposes exact skills and remote MCP manifests, but the hosted MCP implementation remains a separately trusted service boundary with read and mutation access to subscription configuration and analytics. Other rows contain unresolved identities or provenance defects: Sensor Glove describes a robotic hand, Quiet Interfaces is a concept with transcription noise, Testing Plugin omits its plugin slug, Boost AI may conflate vendors, and ChatGPT Images 2.0 may be creator shorthand rather than a publisher version. No source-video analysis credit was added. The latest complete playlist snapshot remains subsequent intake with 4,292 accessible rows, 2,226 current unique video IDs, 2,273 cumulative seen IDs, 2,066 duplicate occurrences, 93 inaccessible entries and four frozen overlaps; it retains zero analysis credit. No configured YouTube credential was available in this run, so that verified snapshot was preserved rather than replaced. Starting ledger matched batch 096.

### Checkpoint after batch 098

4134 of 42280 frozen IDs reconciled; 38146 open. Reviewed 30 previously untouched extracted-tool records spanning coding agents, creative and productivity services, model claims, health technology, job automation, security testing, TTS and mobile monetization, preserving exact frozen fields and stable occurrence paths separately from findings. Three stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Cline at 271201e0432e841a32e04ed4b00ee95d75cf7624, Shannon at ccd96a286f635c6d1d7ccab1e353f7146ed81fc0, and the archived original Piper TTS at 73c04d81d5590ecc46e522de3601ce7fb29fc2be. Each review exposes revision-pinned tree, archive and direct raw URLs, git-archive and file SHA-256 digests, distinguishes implementation, manifests, system or exploit prompts and SKILL.md files, and records actual scan scope, OS and data handling. Static inspection covered 4,360 of 4,559 Cline files, 387 of 410 Shannon files and 198 of 233 Piper files; skipped binaries, oversized files and Cline symlinks are explicit. No dependency, binary, extension, container, model or voice artifact, browser, target exploit, provider request, AV engine or publisher code was executed. Readiness means exact publisher material is retrievable, not safe operation. Cline can edit files, run commands, browse and use MCP; the pinned CLI documentation says one-shot runs default to auto-approved/yolo behavior, so approval policy and isolation are critical. Shannon actively exploits authorized targets and can create, change or delete application data; the exact skill requires a non-production target and written authorization. Piper's original repository is archived and points to a GPL successor, while each voice model remains a separately downloaded artifact with its own digest and license. The batch also records major provenance defects: the Cline row contains a Blue Minds tutorial, alleged DeepSeek V4 Pro, Gemini Omni, Gemma 4, Opus 4.8 and Qwen 3.7-Max identities lack publisher artifacts, and Unlimited-OCR's name and performance claims remain unresolved. Medical claims for Neko Health are constrained to publisher and clinical evidence rather than autonomous diagnosis. No source-video analysis credit was added. The latest complete playlist snapshot remains subsequent intake with 4,292 accessible rows, 2,226 current unique video IDs, 2,273 cumulative seen IDs, 2,066 duplicate occurrences, 93 inaccessible entries and four frozen overlaps; it retains zero analysis credit. No configured YouTube credential was available in this run, so that verified snapshot was preserved rather than replaced. Starting ledger matched batch 097.

### Checkpoint after batch 099

4164 of 42280 frozen IDs reconciled; 38116 open. Reviewed 30 previously untouched extracted-tool records spanning skills, generic connectors, hosted creative and productivity systems, model and hardware claims, health data, advertising and multi-agent simulation, with exact frozen fields and stable occurrence paths preserved separately from findings. Three stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Understand Anything at 772c02e7e29f686adeb863a6424ad34d119bc8bc, Frontend Slides at 9906a34d640d2111f724544cbc50f7f130569ae1, and MiroFish at 7657031ac01184afe2cb220f5ee3545573b5e843. Their reviews expose revision-pinned tree, archive and direct raw URLs, git-archive and file SHA-256 digests, distinguish implementation, SKILL.md, prompts, manifests, installers and configuration, and record actual static-scan scope, OS and data handling. Static inspection covered 516 of 538 Understand Anything files, all 163 Frontend Slides files and 113 of 128 MiroFish files; skipped binaries and oversized artifacts are explicit. Fish Audio was cross-linked to the publisher's Fish Speech repository at 0f8a12e8a651062fdee9c33a894bdccd3a8513f1, with 134 of 137 files statically inspected, but receives zero readiness credit because those open-source bytes do not establish the hosted Fish Audio product, catalogue, models or service terms described by the frozen row. No dependency, installer, browser, container, model weight, uploaded document, provider request, subprocess simulation, AV engine or publisher code was executed. MiroFish outputs are explicitly synthetic simulations rather than observations of real people or validated public opinion. The batch also records a hard Kimiko 2.6 identity collision with a domain-for-sale page; unsupported Gemini Spark, Meta Muse Spark and Microsoft Project Solara identities; and generic Browser, Calendar and Email capability rows that require exact connectors and permission manifests. ChatGPT Health and voice claims remain unverified pending dated first-party evidence and medical/privacy or action-authority boundaries. No source-video analysis credit was added. The latest complete playlist snapshot remains subsequent intake with 4,292 accessible rows, 2,226 current unique video IDs, 2,273 cumulative seen IDs, 2,066 duplicate occurrences, 93 inaccessible entries and four frozen overlaps; it retains zero analysis credit. No configured YouTube credential was available in this run, so that verified snapshot was preserved rather than replaced. Starting ledger matched batch 098.

### Checkpoint after batch 100

4194 of 42280 frozen IDs reconciled; 38086 open. Reviewed 30 previously untouched extracted-tool records spanning skills, model and hardware claims, hosted media and workflow services, robotics, finance, communication and evaluation, preserving exact frozen fields and stable occurrence paths separately from findings. Three stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Skillsmith at 7a9ff943ae8905cdbaf858436f8da961ebc2ebfe, Zed at 4617e17e05838f2de6d9977400ec56096be5d760, and Anthropic's Small Business plugin at ac1fedc80c3113d3e2dee55b7c5a17ff887d0c25. Their reviews expose revision-pinned tree, archive and raw URLs, git-archive and file SHA-256 digests, separate installer and implementation code from SKILL.md prompts, templates, manifests and documentation, and report actual static-scan scope, OS and data handling. Static inspection covered 41 of 42 Skillsmith files, 3,722 of 4,015 Zed files and 1,287 of 1,288 Anthropic plugin files; binaries, oversized files and 254 Zed symlinks were excluded. The Microsoft VibeVoice publisher repository at 16fb2cb1217c9934a886e1948ffb06120caa2df5 was also pinned and 68 of 111 files inspected, but receives zero readiness credit because Microsoft removed the original TTS code after misuse and the pinned package does not substantiate the frozen three-second cloning, 646-language or all-local claims. Braintrust's eval-library at 04486b39047b5ba230f795e52f2935fef651e789 was fully inspected and exposes 24 publisher SKILL.md packages, but receives zero readiness credit for the stable hosted-platform ID because it is methodology and examples rather than the service implementation. No dependency, installer, binary, model weight, voice/audio asset, external agent, OAuth flow, remote MCP server, provider request, evaluation run, AV engine or publisher code was executed. The batch also records provenance contamination for Nano Banana, unsupported N2 API, Nvidia N1X, Project Glasswing and GPT-5.6 Sol identities, and a medical-evidence gap for the SWAN skin-cancer robot. The Small Business package contains a broad remote connector manifest across email, calendar, CRM, accounting, payroll, ads and commerce; its prompt-level approval gates do not replace connector-specific scope and data reviews. No source-video analysis credit was added. The latest complete playlist snapshot remains subsequent intake with 4,292 accessible rows, 2,226 current unique video IDs, 2,273 cumulative seen IDs, 2,066 duplicate occurrences, 93 inaccessible entries and four frozen overlaps; it retains zero analysis credit. No configured YouTube credential was available in this run, so that verified snapshot was preserved rather than replaced. Starting ledger matched batch 099.

### Checkpoint after batch 101

4224 of 42280 frozen IDs reconciled; 38056 open. Reviewed 30 previously untouched extracted-tool records spanning coding agents, model and feature claims, media generation, browser and meeting integrations, security tools, robotics, privacy and research models, preserving exact frozen fields and stable occurrence paths separately from findings. Three stable IDs now meet the source-readiness evidence rule at pinned publisher revisions: Jcode at 38cbe4411b9ba2bb0fa21053fb4412d208abc725, MoneyPrinter at 2a7c6bc6e8fab6e01fa740c4311d9e1e233b0262, and Meta FAIR V-JEPA at 51c59d518fc63c08464af6de585f78ac0c7ed4d5. Their reviews expose revision-pinned tree, archive and raw URLs, git-archive and file SHA-256 digests, distinguish implementation and prompt assembly from manifests, configs and documentation, and report actual static-scan scope, OS and data handling. Static inspection covered 3,569 of 3,614 Jcode files, 42 of 44 MoneyPrinter files and all 62 V-JEPA files; skipped binaries and oversized artifacts are explicit. No dependency, installer, compiled binary, OAuth flow, browser/computer control, provider call, model/checkpoint, media/voice service, dataset, distributed GPU job, AV engine or publisher code was executed. Jcode's pinned package has broad shell, browser, computer, Gmail/calendar, MCP, multi-agent and self-development authority; self-dev can modify, compile and reload its own source, so readiness means retrievable bytes rather than safe autonomous use. MoneyPrinter uses local Ollama for script and metadata but still has network media/search/voice paths, local binaries and a Postgres queue; it proves video generation code, not income or safe auto-publishing. V-JEPA is an unsupervised visual-representation research system rather than a general generative world simulator; code, datasets and checkpoints remain separate. The batch also records hard provenance gaps for Grok Build, Hyperagent, Monid, the AI Writing Humanizer, Claude Skill Kit and Figital; sponsored or internally inconsistent evidence for Higgsfield, Seedance 3.0 and VideoProc; and unsupported GPT-5.6 Luna/Sol/Terra/Pro identities. Exploit GPT and Burp AI remain defensive, authorization-bound security leads rather than unrestricted exploitation tools. No source-video analysis credit was added. The latest complete playlist snapshot remains subsequent intake with 4,292 accessible rows, 2,226 current unique video IDs, 2,273 cumulative seen IDs, 2,066 duplicate occurrences, 93 inaccessible entries and four frozen overlaps; it retains zero analysis credit. No configured YouTube credential was available in this run, so that verified snapshot was preserved rather than replaced. Starting ledger matched batch 100.
