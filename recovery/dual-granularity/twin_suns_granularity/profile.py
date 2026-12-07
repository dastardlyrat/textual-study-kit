from pathlib import Path
import re, sqlite3, hashlib, json, csv, math, statistics as st, collections as C, bisect
ROOT=Path(__file__).resolve().parent
SOURCE=ROOT.parent/'Twin-Suns-Symbols(1).md'
DB=ROOT.parent/'twin_suns_forensics/results/corpus.sqlite'
EXPECTED='6ba2b7a95fa0b3e76218292575ad6ac2cc7466781169fa0f1f1f276a7ae1fb24'
raw=SOURCE.read_bytes(); assert hashlib.sha256(raw).hexdigest()==EXPECTED
text=raw.decode('utf-8'); lines=text.splitlines(keepends=True); offsets=[0]
for l in lines:offsets.append(offsets[-1]+len(l))
SYMBOL=re.compile(r'\*\*`\{([^{}\r\n]*)\}`\*\*')
WORD=re.compile(r"[A-Za-z]+(?:['’\-][A-Za-z]+)*['’]?")
PAGE=re.compile(r'^#### Page (\d+)\s*$')
STRUCT=re.compile(r'^\s*(?:#|---\s*$|[-*+]\s|\d+[.)]\s|\||```|\[|\*\*`\{)')
META=re.compile(r'^\s*(?:Name|Class|Type|Make|Style|Description|Inspection|Covers|Creator|Size|Hands|Attributes|Inventory|Slots|Damage|Accuracy|Modifier)\s{2,}',re.I)
DIRECTIVE=re.compile(r'^\s*(?:prompt\b|pause\b|read\b|reread\b|pick\s+one\s+response\b|choose\s+one\s+(?:response|option)\b|ask the player\b|tell the player\b|wait\s+for\s+\d+\s+seconds\b)',re.I)
MECH=re.compile(r'\b(?:the\s+player(?:s|\'s)?|storyteller|game\s+master|legendary\s+feat\s+points?|skill\s+checks?|experience\s+points?|hit\s+points?|stamina\s+points?|roll\s+(?:a\s+)?d\d+|without\s+prompt|speak\s+the\s+prompt|on\s+(?:a\s+)?(?:success|failure)\s+roll)\b',re.I)
MARKUP=re.compile(r'\]\(#|\*\*|`|\|\s*\||^\s*\[',re.M)
conn=sqlite3.connect(f'file:{DB}?mode=ro',uri=True); conn.row_factory=sqlite3.Row
segments=list(conn.execute('select * from segment order by id')); words=list(conn.execute('select w.*,s.start_char,s.end_char,s.start_byte,s.end_byte from word w join segment s on s.id=w.segment_id order by w.id'))
assert ''.join(r['raw'] for r in segments)==text
assert len(words)==77378
word_starts=[r['start_char'] for r in words]; page=0; candidates=[]; active=None
# Every explicit presentation marker gets its own candidate, including embedded markers.
# End at any new marker, structural line, blank, or page break; no auto page joins.
def finish():
 global active
 if active is not None:
  a=active; s=text[a['start']:a['end']]; a['text']=s; reasons=[]
  if DIRECTIVE.match(s):reasons.append('PRESENTATION_DIRECTIVE')
  if MECH.search(s):reasons.append('MECHANICS_LANGUAGE_REVIEW')
  if MARKUP.search(s):reasons.append('MARKUP_OR_MIXED_SPAN_REVIEW')
  if not WORD.search(s):reasons.append('EMPTY_OR_NONLEXICAL')
  if a['cut']=='NEXT_SYMBOL':reasons.append('ADJACENT_SYMBOL_REVIEW')
  if a['cut']=='PAGE_BOUNDARY' and not re.search(r'[.!?][\s"\')\]]*$',s):reasons.append('UNFINISHED_PAGE_BOUNDARY_REVIEW')
  a['status']='EXCLUDED_DIRECTIVE' if 'PRESENTATION_DIRECTIVE' in reasons else ('REVIEW' if reasons else 'PROSE_CANDIDATE')
  a['reasons']='|'.join(reasons) or 'EXPLICIT_PRESENTATION_NO_DETECTED_OPERATIONAL_MARKERS'
  candidates.append(a); active=None
for i,line in enumerate(lines):
 t=line.rstrip('\r\n'); o=offsets[i]; pm=PAGE.fullmatch(t.strip())
 if pm:
  if active:active['cut']='PAGE_BOUNDARY';finish()
  page=int(pm[1]);continue
 if page<23:continue
 matches=list(SYMBOL.finditer(t))
 if matches:
  if active:active['cut']='NEW_MARKER_LINE';finish()
  for j,m in enumerate(matches):
   if m[1]!='"':continue
   end=matches[j+1].start() if j+1<len(matches) else len(t)
   active={'id':len(candidates)+1,'page':page,'line':i+1,'marker_start':o+m.start(),'start':o+m.end(),'end':o+end,'embedded':bool(t[:m.start()].strip()),'cut':'NEXT_SYMBOL' if j+1<len(matches) else 'EOF'}
   if j+1<len(matches):finish()
  continue
 if active:
  if not t.strip() or STRUCT.match(t) or META.match(t):
   j=i
   while j<len(lines) and (not lines[j].strip() or lines[j].strip()=='---'):j+=1
   active['cut']='PAGE_BOUNDARY' if j<len(lines) and PAGE.fullmatch(lines[j].strip()) else 'STRUCTURAL_OR_BLANK';finish()
  else:active['end']=o+len(t)
finish()
# Attach exact lexical occurrences from the original reconstruction ledger; compare with source spans.
selected=set(); assigned=set(); candidate_rows=[]; prose=[]; review=[]
for a in candidates:
 lo=bisect.bisect_left(word_starts,a['start']);hi=bisect.bisect_left(word_starts,a['end']); w=[r for r in words[lo:hi] if r['end_char']<=a['end']]
 assert not assigned.intersection(r['id'] for r in w)
 assigned.update(r['id'] for r in w);a['words']=len(w);a['word_ids']=[r['id'] for r in w]
 a['end_line']=bisect.bisect_right(offsets,a['end'])
 a['span_sha256']=hashlib.sha256(a['text'].encode()).hexdigest()
 if a['status']=='PROSE_CANDIDATE':
  # No embedded symbol, Markdown anchor, or detected operational language admitted.
  assert not SYMBOL.search(a['text']) and not MECH.search(a['text']) and not DIRECTIVE.match(a['text']) and not MARKUP.search(a['text'])
  selected.update(a['word_ids']);prose.append(a)
 else:review.append(a)
 candidate_rows.append({k:v for k,v in a.items() if k!='word_ids'})
# Full membership ledger: explicit exclusion, review, or prose candidate. Unmarked source is not assumed mechanics.
status_by_id={wid:(a['status'],a['id']) for a in candidates for wid in a['word_ids']}
# Unresolved and quoted outside markers may contain prose; queue instead of dropping from review.
review_streams={'unresolved_body','quoted_span_candidate','presentation_candidate','quoted_presentation_candidate'}
def membership(w):
 if w['id'] in status_by_id:return status_by_id[w['id']]
 return ('UNMARKED_PROSE_REVIEW' if w['stream'] in review_streams else 'OUTSIDE_EXPLICIT_PROSE_SCOPE',0)
# Granularity: source-connected blocks and surface units. Punctuation is proxy, never syntax/meter.
def describe(v):
 if not v:return {'count':0,'status':'NO_ELIGIBLE_UNITS'}
 s=sorted(v);q=lambda p:s[round((len(s)-1)*p)]
 return {'count':len(s),'mean':round(st.mean(s),6),'median':st.median(s),'p10':q(.1),'p90':q(.9),'max':max(s),'population_sd':round(st.pstdev(s),6)}
def stats(groups):
 ws=[w for g in groups for w in g]; n=len(ws);c=C.Counter(w['normalized'] for w in ws);stop=sum(w['markers']!='SW.NONE' for w in ws)
 # window never crosses discontinuous spans; no artificial adjacency.
 msum=mcount=0
 for g in groups:
  if len(g)<100:continue
  cc=C.Counter(w['normalized'] for w in g[:100]);msum+=len(cc)/100;mcount+=1
  for i in range(100,len(g)):
   x=g[i-100]['normalized'];cc[x]-=1
   if not cc[x]:del cc[x]
   cc[g[i]['normalized']]+=1;msum+=len(cc)/100;mcount+=1
 return {'words':n,'types':len(c),'hapax':sum(x==1 for x in c.values()),'ttr':round(len(c)/n,6) if n else 'UNRESOLVED','stop_candidates':stop,'stop_share':round(stop/n,6) if n else 'UNRESOLVED','entropy_bits':round(-sum(v/n*math.log2(v/n) for v in c.values()),6) if n else 'UNRESOLVED','word_letters':describe([sum(ch.isalpha() for ch in w['surface']) for w in ws]),'blocks_words':describe([len(g) for g in groups if g]),'within_block_mattr100':round(msum/mcount,6) if mcount else 'NO_ELIGIBLE_WINDOWS','mattr_windows':mcount,'top_words':c.most_common(20)}
# Use exact word positions and punctuation segment kinds to avoid periods in symbols or anchors.
punc=[s for s in segments if s['kind']=='punct' and s['raw'] in '.!?;:,']; pstarts=[s['start_char'] for s in punc]
def gran(groups,span_ranges):
 result={}
 for name,chars in [('sentence_proxy','.!?'),('clause_proxy','.!?;:'),('pause_proxy','.!?;:,')]:
  complete=[];tails=[];counts=C.Counter()
  for g,(a,b) in zip(groups,span_ranges):
   if not g:continue
   pos=[w['start_char'] for w in g]; last=0
   for p in punc[bisect.bisect_left(pstarts,a):bisect.bisect_left(pstarts,b)]:
    if p['raw'] not in chars:continue
    idx=bisect.bisect_left(pos,p['start_char']);counts[p['raw']]+=1
    if idx>last:complete.append(idx-last);last=idx
   if len(g)>last:tails.append(len(g)-last)
  assert sum(complete)+sum(tails)==sum(map(len,groups))
  result[name]={'terminated_units':describe(complete),'unterminated_tails':describe(tails),'punctuation_counts':dict(counts),'word_conservation':sum(complete)+sum(tails)}
 return result
hybrid=C.defaultdict(list)
for w in words:hybrid[w['block']].append(w)
# For hybrid blocks, include punctuation up to actual segment end, not just last word.
block_bounds={}
for s in segments:
 if s['block'] not in block_bounds:block_bounds[s['block']]=[s['start_char'],s['end_char']]
 else:block_bounds[s['block']][1]=s['end_char']
hgroups=list(hybrid.values());hranges=[tuple(block_bounds[k]) for k in hybrid]
p_groups=[[words[i-1] for i in a['word_ids']] for a in prose];p_ranges=[(a['start'],a['end']) for a in prose]
# Dialogue split: only balanced literal quotation marks, no inference of speaker. Count unquoted separately; not guaranteed narration.
qgroups=[];ugroups=[];q_unresolved=0;quote_spans=0
for a,g in zip(prose,p_groups):
 q=[a['start']+m.start() for m in re.finditer('"',a['text'])]
 if len(q)%2:q_unresolved+=len(g);continue
 quote_spans+=len(q)//2
 prev=None;dest=None
 for w in g:
  mode=bisect.bisect_right(q,w['start_char'])%2
  if mode!=prev:
   dest=[];(qgroups if mode else ugroups).append(dest);prev=mode
  dest.append(w)
mem=C.Counter(membership(w)[0] for w in words); cs=C.Counter(a['status'] for a in candidates)
assert sum(mem.values())==len(words) and mem['PROSE_CANDIDATE']==len(selected)
assert sum(map(len,qgroups))+sum(map(len,ugroups))+q_unresolved==len(selected)
result={'schema':'granularity-profile/0.2','source_sha256':EXPECTED,'branch_status':'PROVISIONAL_PROSE_SELECTION_NOT_HUMAN_ADJUDICATED','authority_effect':'NONE','presentation_candidates':dict(cs),'embedded_candidates':sum(a['embedded'] for a in candidates),'embedded_prose_candidates':sum(a['embedded'] for a in prose),'membership_words':dict(mem),'hybrid':{**stats(hgroups),'granularity':gran(hgroups,hranges)},'hybrid_body':{**stats([g for g in hgroups if g[0]['page']>=23]),'granularity':gran([g for g in hgroups if g[0]['page']>=23],[r for g,r in zip(hgroups,hranges) if g[0]['page']>=23])},'prose':{**stats(p_groups),'granularity':gran(p_groups,p_ranges)},'quote_analysis':{'balanced_quote_spans':quote_spans,'quoted':stats(qgroups),'unquoted':stats(ugroups),'unbalanced_passage_words_held':q_unresolved},'limitations':['No page-spanning or unmarked passage automatically joined.','Prose candidates may contain implicit operational language, unmarked dialogue, or formatting artifacts; explicit exclusions and review are not a semantic purity certification.','Punctuation-boundary measures are proxies, not actual sentence, clause, or phrase parses.','All branching alternatives retained independently in source order; no narrative route inferred.','Full hybrid includes frontmatter, headings and navigation labels; source blocks differ from prose spans.','No dependency parser, contextual semantic labeling, syllable or metrical qualification in this tranche.']}
with (ROOT/'granularity_profiles.json').open('x') as f:json.dump(result,f,indent=2,ensure_ascii=True,allow_nan=False);f.write('\n')
with (ROOT/'span_review_ledger.csv').open('x',newline='',encoding='utf-8') as f:
 writer=csv.DictWriter(f,fieldnames=list(candidate_rows[0]));writer.writeheader();writer.writerows(candidate_rows)
with (ROOT/'occurrence_membership.csv').open('x',newline='',encoding='utf-8') as f:
 wr=csv.writer(f);wr.writerow(['word_id','segment_id','page','line','start_char','end_char','surface','normalized','branch_status','candidate_id']);wr.writerows([w['id'],w['segment_id'],w['page'],w['line'],w['start_char'],w['end_char'],w['surface'],w['normalized'],*membership(w)] for w in words)
with (ROOT/'prose_candidate_spans.jsonl').open('x',encoding='utf-8') as f:
 for a in prose:f.write(json.dumps({k:v for k,v in a.items() if k!='word_ids'},ensure_ascii=True)+'\n')
print(json.dumps(result,indent=2))
