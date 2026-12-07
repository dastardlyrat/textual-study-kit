from pathlib import Path
import json,csv,sqlite3,collections as C,hashlib,statistics as S
R=Path(__file__).resolve().parent; B=R.parent
p=json.loads((R/'profiles.json').read_text()); m=list(csv.DictReader((B/'twin_suns_granularity/occurrence_membership.csv').open())); units=list(csv.DictReader((R/'sentence_units.csv').open())); clauses=list(csv.DictReader((R/'clause_proxies.csv').open()))
source=(B/'Twin-Suns-Symbols(1).md').read_bytes(); text=source.decode(); c=sqlite3.connect((B/'twin_suns_forensics/results/corpus.sqlite').as_uri()+'?mode=ro',uri=True); c.row_factory=sqlite3.Row
w={r['id']:r for r in c.execute('select w.id,w.normalized,w.surface,w.markers,w.page,s.start_char,s.end_char,g.pos,r.status,r.syllable_min,r.syllable_max from word w join segment s on w.segment_id=s.id left join grammar g on g.word_id=w.id join rhythm r on r.word_id=w.id')}
mem={int(r['word_id']):r['branch_status'] for r in m}; selected={i for i,s in mem.items() if s=='PROSE_CANDIDATE'}
# Verify actual unit membership and nested clauses from serialized ledgers (not generation state).
byunit=C.defaultdict(list)
for r in clauses:byunit[r['unit']].append(r)
seen=C.defaultdict(set); rhythm=C.defaultdict(lambda:C.defaultdict(C.Counter)); lengths=C.defaultdict(lambda:C.defaultdict(list)); unit_repetition=C.defaultdict(C.Counter); signatures=C.defaultdict(C.Counter)
for r in units:
 br=r['branch']; a,b=int(r['first_word_id']),int(r['last_word_id']); ids=list(range(a,b+1)); n=len(ids); assert n==int(r['word_count']); assert not seen[br].intersection(ids);seen[br].update(ids)
 assert hashlib.sha256(','.join(map(str,ids)).encode()).hexdigest()==r['word_id_sha256']; assert w[a]['start_char']==int(r['start_char']) and w[b]['end_char']==int(r['last_word_end_char']); assert all(text[w[i]['start_char']:w[i]['end_char']]==w[i]['surface'] for i in ids)
 ci=[]
 for q in byunit[r['unit']]:
  assert q['branch']==br; sub=list(range(int(q['first_word_id']),int(q['last_word_id'])+1));assert len(sub)==int(q['word_count']);ci.extend(sub)
 assert ci==ids
 if r['terminator']=='UNTERMINATED':continue
 # Compare equal-length bins to expose the dependence of pronunciation coverage on unit length.
 bin='01-05' if n<=5 else '06-10' if n<=10 else '11-20' if n<=20 else '21-40' if n<=40 else '41+'
 rr=rhythm[br][bin];rr['units']+=1; covered=all(w[i]['status']!='UNRESOLVED' for i in ids); single=all(w[i]['status']=='DICT_SINGLE_STRESS' for i in ids);rr['all_dictionary_covered']+=covered;rr['all_single_stress']+=single
 if covered:lengths[br][bin].append((sum(w[i]['syllable_min'] for i in ids)/n,sum(w[i]['syllable_max'] for i in ids)/n))
 if n>=3:unit_repetition[br][tuple(w[i]['normalized'] for i in ids)]+=1
 if n>=3 and all(w[i]['pos'] for i in ids):signatures[br][tuple(w[i]['pos'] for i in ids)]+=1
assert seen['GP-H']==set(w) and seen['GP-P']==selected
result={'schema':'granularity-comparison/0.3','comparison_scope':'GP-P selected subset of GP-H; residual is not synonymous with mechanics','source_sha256':hashlib.sha256(source).hexdigest(),'verification':'SERIALIZED_UNIT_AND_NESTED_CLAUSE_COVERAGE_PASS','disjoint_membership':{},'length_stratified_rhythm':{},'terminated_recurrence':{}}
for label,ids in [('GP-P',selected),('GP-H_MINUS_GP-P',set(w)-selected)]:
 n=len(ids);wc=C.Counter(w[i]['normalized'] for i in sorted(ids));result['disjoint_membership'][label]={'words':n,'types':len(wc),'stop_candidates':sum(w[i]['markers']!='SW.NONE' for i in ids),'pronunciation_unresolved':sum(w[i]['status']=='UNRESOLVED' for i in ids),'top_words':wc.most_common(20),'cue_per_1000':{x:round(wc[x]*1000/n,4) for x in ('then','if','but','that','you','player','and','as','which')}}
for br,groups in rhythm.items():
 result['length_stratified_rhythm'][br]={}
 for bin,rr in sorted(groups.items()):
  v=lengths[br][bin];result['length_stratified_rhythm'][br][bin]={**rr,'all_covered_pct':round(rr['all_dictionary_covered']/rr['units']*100,3),'mean_syllables_per_word_min':round(S.mean(x[0] for x in v),4) if v else 'NO_ELIGIBLE_UNITS','mean_syllables_per_word_max':round(S.mean(x[1] for x in v),4) if v else 'NO_ELIGIBLE_UNITS'}
 result['terminated_recurrence'][br]={'distinct_repeated_word_sequences_ge3':sum(v>1 for v in unit_repetition[br].values()),'participating_units':sum(v for v in unit_repetition[br].values() if v>1),'distinct_repeated_pos_sequences_ge3':sum(v>1 for v in signatures[br].values())}
with (R/'comparison.json').open('x') as f:json.dump(result,f,indent=2);f.write('\n')
print(json.dumps(result,indent=2))
