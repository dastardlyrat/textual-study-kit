from pathlib import Path
import csv, json, sqlite3, hashlib, bisect, collections as C, statistics as S, re, math
ROOT=Path(__file__).resolve().parent
BASE=ROOT.parent
src=BASE/'Twin-Suns-Symbols(1).md'; db=BASE/'twin_suns_forensics/results/corpus.sqlite'; prev=BASE/'twin_suns_granularity'
sha=lambda b:hashlib.sha256(b).hexdigest()
expected='6ba2b7a95fa0b3e76218292575ad6ac2cc7466781169fa0f1f1f276a7ae1fb24'
inputs={str(p.relative_to(BASE)):sha(p.read_bytes()) for p in [src,db,prev/'occurrence_membership.csv',prev/'span_review_ledger.csv',prev/'granularity_profiles.json']}
assert inputs[str(src.relative_to(BASE))]==expected
text=src.read_bytes().decode('utf-8'); conn=sqlite3.connect(db.as_uri()+'?mode=ro',uri=True);conn.row_factory=sqlite3.Row
seg=list(conn.execute('select * from segment order by id')); words=list(conn.execute('select w.*,s.start_char,s.end_char,g.pos,g.chunk,r.status as rhythm_status,r.stress_variants,r.syllable_min,r.syllable_max from word w join segment s on s.id=w.segment_id left join grammar g on g.word_id=w.id left join rhythm r on r.word_id=w.id order by w.id'))
assert ''.join(x['raw'] for x in seg)==text and len(words)==77378
membership=list(csv.DictReader((prev/'occurrence_membership.csv').open())); spans=list(csv.DictReader((prev/'span_review_ledger.csv').open())); assert len(membership)==len(words)
for m,w in zip(membership,words): assert int(m['word_id'])==w['id'] and m['surface']==w['surface'] and int(m['start_char'])==w['start_char'] and int(m['end_char'])==w['end_char']
selected={int(m['word_id']) for m in membership if m['branch_status']=='PROSE_CANDIDATE'}
by_block=C.defaultdict(list); by_span=C.defaultdict(list); bounds={}
for w,m in zip(words,membership):
 by_block[w['block']].append(w)
 if w['id'] in selected:by_span[int(m['candidate_id'])].append(w)
for s in seg:
 if s['block'] not in bounds:bounds[s['block']]=[s['start_char'],s['end_char']]
 else:bounds[s['block']][1]=s['end_char']
spans_by_id={int(s['id']):s for s in spans}
for i,g in by_span.items():
 s=spans_by_id[i];a,b=int(s['start']),int(s['end']); assert s['status']=='PROSE_CANDIDATE' and sha(text[a:b].encode())==s['span_sha256'] and all(a<=w['start_char']<w['end_char']<=b for w in g)
H=[(str(k),*bounds[k],g) for k,g in by_block.items()]; P=[(str(k),int(spans_by_id[k]['start']),int(spans_by_id[k]['end']),g) for k,g in by_span.items()]
punct=[s for s in seg if s['kind']=='punct' and any(c in '.!?;:,' for c in s['raw'])]; ps=[s['start_char'] for s in punct]
# Only explicit local conventions, never infer a join or correct source spelling.
abbr={'mr','mrs','ms','dr','prof','st','jr','sr','vs','etc','fig','no'}
markers={'if','then','else','unless','although','though','because','while','when','whereas','until','before','after','but','and','or','that','which','who','whose','whom','whether','as','since'}
units=[]; clauses=[]; cues=[]; repeats=[]; decisions=[]; profiles={}
def desc(v):
 return {'count':len(v),'mean':round(S.mean(v),5),'median':S.median(v),'p90':sorted(v)[round(.9*(len(v)-1))],'max':max(v)} if v else {'count':0,'status':'NO_ELIGIBLE_UNITS'}
def digest_ids(g): return sha(','.join(str(w['id']) for w in g).encode())
def split(g,a,b,branch,k):
 starts=[w['start_char'] for w in g]; out=[]; last=0
 for p in punct[bisect.bisect_left(ps,a):bisect.bisect_left(ps,b)]:
  for j,c in enumerate(p['raw']):
   if c not in '.!?': continue
   loc=p['start_char']+j; i=bisect.bisect_left(starts,loc)
   if i<=last:continue
   # Hold a period inside a contiguous decimal or alphabetic initial sequence; retain its decision.
   left=text[loc-1:loc]; right=text[loc+1:loc+2]
   prevword=g[i-1]; adj=prevword['end_char']==loc
   reason='TERMINATOR_CANDIDATE'
   if c=='.' and left.isdigit() and right.isdigit():reason='HELD_DECIMAL'
   elif c=='.' and adj and (prevword['normalized'] in abbr or (len(prevword['surface'])==1 and prevword['surface'].isupper())) and i<len(g):reason='HELD_ABBREVIATION_OR_INITIAL'
   elif c=='.' and right=='.':reason='HELD_ELLIPSIS_CONTINUATION'
   decisions.append([branch,k,loc,c,reason])
   if reason!='TERMINATOR_CANDIDATE':continue
   out.append((g[last:i],c,loc));last=i
 if last<len(g):out.append((g[last:],'UNTERMINATED',b))
 assert [w['id'] for q,_,_ in out for w in q]==[w['id'] for w in g]
 return out
for branch,groups in [('GP-H',H),('GP-P',P)]:
 lengths=[]; tails=[]; clength=[]; punctcnt=C.Counter(); ccounts=C.Counter(); patterns=C.Counter(); sig=C.Counter(); adj=C.Counter(); ngrams={2:C.Counter(),3:C.Counter()}; unit_ngrams=C.Counter(); pos_covered=0; completed=0; rhythm_status=C.Counter(); syll=[]; rhythm_units=C.Counter(); stress_length=[]; within_group_pairs=0; prefix_eligible=C.Counter(); prefix_match=C.Counter(); exact_units=C.Counter(); prefix_all=C.Counter(); unit_count=0; unit_words=0
 for k,a,b,g in groups:
  prev_unit=None; previous=None
  for n in (2,3):
   ns=[w['normalized'] for w in g]; ngrams[n].update(zip(*(ns[i:] for i in range(n))))
  for wi,(ug,term,end) in enumerate(split(g,a,b,branch,k),1):
   uid=f'{branch}:{k}:{wi}'; unit_count+=1; unit_words+=len(ug); ns=tuple(w['normalized'] for w in ug); st=ug[0]['start_char']; last=ug[-1]['end_char']; assert st<=last<=b
   if term=='UNTERMINATED':tails.append(len(ug))
   else:lengths.append(len(ug));punctcnt[term]+=1;completed+=1
   units.append([branch,k,uid,ug[0]['id'],ug[-1]['id'],st,last,end,term,len(ug),digest_ids(ug)])
   if len(ns)>=3:exact_units[ns]+=1
   for n in (2,3):
    if len(ns)>=n:prefix_all[(n,ns[:n])]+=1
   if prev_unit is not None:
    within_group_pairs+=1
    for n in (1,2,3):
     if len(prev_unit)>=n and len(ns)>=n:
      prefix_eligible[n]+=1
      if prev_unit[:n]==ns[:n]:
       prefix_match[n]+=1;repeats.append([branch,k,previous,uid,n,' '.join(ns[:n]),'ADJACENT_UNIT_OPENING_MATCH'])
   prev_unit=ns;previous=uid
   for w in ug:
    if w['normalized'] in markers:ccounts[w['normalized']]+=1;cues.append([branch,uid,w['id'],w['start_char'],w['normalized'],w['pos'] or 'UNRESOLVED','SURFACE_CLAUSE_OR_COORDINATION_CUE'])
   # Split only at colon and semicolon within sentence candidate; commas are separate pauses, not clause labels.
   starts=[w['start_char'] for w in ug]; offset=0
   for p in punct[bisect.bisect_left(ps,st):bisect.bisect_left(ps,end)]:
    for j,c in enumerate(p['raw']):
     if c not in ';:':continue
     loc=p['start_char']+j;i=bisect.bisect_left(starts,loc)
     if i>offset and i<len(ug):
      q=ug[offset:i];clauses.append([branch,uid,q[0]['id'],q[-1]['id'],len(q),c]);clength.append(len(q));offset=i
   q=ug[offset:];clauses.append([branch,uid,q[0]['id'],q[-1]['id'],len(q),term]);clength.append(len(q))
   pos_covered+=sum(bool(w['pos']) for w in ug)
   if all(w['pos'] for w in ug) and len(ug)>=3:sig[tuple(w['pos'] for w in ug)]+=1
   for w in ug:rhythm_status[w['rhythm_status'] or 'UNRESOLVED']+=1
   if all(w['rhythm_status'] in ('DICT_SINGLE_STRESS','DICT_MULTIPLE_STRESS') for w in ug):
    rhythm_units['ALL_DICTIONARY_COVERED']+=1; syll.append((sum(w['syllable_min'] for w in ug),sum(w['syllable_max'] for w in ug)))
    if all(w['rhythm_status']=='DICT_SINGLE_STRESS' for w in ug):rhythm_units['ALL_SINGLE_STRESS_PATTERN']+=1;stress_length.append(sum(w['syllable_min'] for w in ug))
   else:rhythm_units['HAS_UNRESOLVED_WORD']+=1
 nwords=sum(len(g) for _,_,_,g in groups);assert unit_words==nwords and sum(lengths)+sum(tails)==nwords and sum(clength)==nwords and sum(rhythm_status.values())==nwords
 profiles[branch]={'words':nwords,'source_groups':len(groups),'sentence_candidates':{'terminated':desc(lengths),'unterminated':desc(tails),'terminator_counts':dict(punctcnt)},'clause_punctuation_units':desc(clength),'cue_counts':dict(ccounts),'adjacent_unit_pairs':within_group_pairs,'prefix_eligible':dict(prefix_eligible),'prefix_matches':dict(prefix_match),'repeated_complete_or_tail_sequences_ge3':{'distinct_repeated':sum(v>1 for v in exact_units.values()),'participating_units':sum(v for v in exact_units.values() if v>1),'top':[[list(k),v] for k,v in exact_units.most_common(15) if v>1]},'top_openings':[[n,list(k),v] for (n,k),v in prefix_all.most_common(30)],'ngrams_within_source_groups':{str(n):[[list(k),v] for k,v in c.most_common(25)] for n,c in ngrams.items()},'pos_candidate_coverage':pos_covered,'pos_signatures_ge3':{'distinct_repeated':sum(v>1 for v in sig.values()),'top':[[list(k),v] for k,v in sig.most_common(15) if v>1]},'dictionary_rhythm':{'word_status':dict(rhythm_status),'unit_status':dict(rhythm_units),'syllable_min':desc([a for a,b in syll]),'syllable_max':desc([b for a,b in syll]),'single_pattern_syllables':desc(stress_length)}}
# verify coordinate and disjoint coverage independently via ID intervals from each unit ledger
for branch,expected_ids in [('GP-H',set(range(1,77379))),('GP-P',selected)]:
 seen=set();count=0
 for r in units:
  if r[0]!=branch:continue
  g=words[r[3]-1:r[4]]
  if not (len(g)==r[9] and digest_ids(g)==r[10] and not seen.intersection(w['id'] for w in g)):
   print('FAILED',r,'slice',len(g),[w['id'] for w in g[:8]],'seen',list(seen.intersection(w['id'] for w in g))[:8]); raise AssertionError('noncontiguous unit')
  assert g[0]['start_char']==r[5] and g[-1]['end_char']==r[6];seen.update(w['id'] for w in g);count+=len(g)
 assert seen==expected_ids and count==len(expected_ids)
 assert sum(r[4] for r in clauses if r[0]==branch)==len(expected_ids)
for rel,h in inputs.items():assert sha((BASE/rel).read_bytes())==h
for name,header,rows in [('sentence_units',['branch','group','unit','first_word_id','last_word_id','start_char','last_word_end_char','boundary_char','terminator','word_count','word_id_sha256'],units),('clause_proxies',['branch','unit','first_word_id','last_word_id','word_count','boundary'],clauses),('construction_cues',['branch','unit','word_id','start_char','form','pos_candidate','status'],cues),('adjacent_opening_recurrence',['branch','group','previous_unit','current_unit','prefix_words','prefix','status'],repeats),('boundary_decisions',['branch','group','char_offset','punctuation','decision'],decisions)]:
 with (ROOT/(name+'.csv')).open('x',newline='',encoding='utf-8') as f:w=csv.writer(f);w.writerow(header);w.writerows(rows)
result={'schema':'dual-granularity/0.3','source_sha256':expected,'inputs_sha256':inputs,'authority_effect':'NONE','prose_status':'PROVISIONAL_UNADJUDICATED','profiles':profiles,'boundary_decisions':{br:dict(C.Counter(r[4] for r in decisions if r[0]==br)) for br in profiles},'validation':{'source_reconstruction':'PASS','membership_alignment':'PASS','selected_span_hashes_and_bounds':'PASS','unit_id_conservation_no_duplicates':'PASS','clause_proxy_word_conservation':'PASS','rhythm_word_conservation':'PASS','inputs_unchanged':'PASS'},'limitations':['Punctuation candidates, not validated sentences or clauses.','Abbreviation list and uppercase initial rule are provisional and may hold genuine boundaries.','No joins across source groups, pages or branching alternatives.','Repeated openings and POS sequences are not validated rhetorical devices or syntactic parses.','Dictionary stress is lexical, not performed rhythm or meter.','GP-P remains a candidate selection; no additional spans admitted.','GP-H contains frontmatter and mechanical data.']}
with (ROOT/'profiles.json').open('x') as f:json.dump(result,f,indent=2,ensure_ascii=True,allow_nan=False);f.write('\n')
for br,p in profiles.items():print(br,json.dumps({k:v for k,v in p.items() if k not in ('ngrams_within_source_groups','top_openings','pos_signatures_ge3','repeated_complete_or_tail_sequences_ge3')},indent=2));print('repeat',p['repeated_complete_or_tail_sequences_ge3']);print('top_openings',p['top_openings'][:10]);print('pos_sig',p['pos_signatures_ge3']['distinct_repeated'])
print(result['boundary_decisions'])
