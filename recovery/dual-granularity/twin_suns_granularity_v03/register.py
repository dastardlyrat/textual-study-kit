from pathlib import Path
import csv,json,sqlite3,collections as C,bisect,re
R=Path(__file__).resolve().parent;B=R.parent; t=(B/'Twin-Suns-Symbols(1).md').read_text(); c=sqlite3.connect((B/'twin_suns_forensics/results/corpus.sqlite').as_uri()+'?mode=ro',uri=True);c.row_factory=sqlite3.Row
# Read source bytes directly to retain exact newline coordinates.
t=(B/'Twin-Suns-Symbols(1).md').read_bytes().decode(); words={w['id']:w for w in c.execute('select w.*,s.start_char,s.end_char from word w join segment s on s.id=w.segment_id')}; spans={int(x['id']):x for x in csv.DictReader((B/'twin_suns_granularity/span_review_ledger.csv').open()) if x['status']=='PROSE_CANDIDATE'}; groups=C.defaultdict(list)
for m in csv.DictReader((B/'twin_suns_granularity/occurrence_membership.csv').open()):
 if m['branch_status']=='PROSE_CANDIDATE':groups[int(m['candidate_id'])].append(words[int(m['word_id'])])
reg=C.defaultdict(C.Counter); pages=C.defaultdict(C.Counter); sequences=C.defaultdict(C.Counter); rows=[]
for key,g in groups.items():
 a,b=int(spans[key]['start']),int(spans[key]['end']); quotes=[a+m.start() for m in re.finditer('"',t[a:b])]; previous=None; last=None
 for w in g:
  label='QUOTE_BOUNDARY_UNRESOLVED' if len(quotes)%2 else 'BALANCED_QUOTED' if bisect.bisect_right(quotes,w['start_char'])%2 else 'BALANCED_UNQUOTED'
  reg[label][w['normalized']]+=1; pages[w['page']][label]+=1; rows.append([w['id'],key,w['page'],label])
  if previous==label:sequences[label][(last,w['normalized'])]+=1
  previous=label;last=w['normalized']
assert len(rows)==39368 and len(set(x[0] for x in rows))==39368
cue=['i','you','we','he','she','they','said','says','then','if','but','that','and','not','there','can','could','would','will']
report={k:{'words':sum(v.values()),'types':len(v),'cue_per_1000':{x:round(v[x]*1000/sum(v.values()),4) for x in cue},'top_bigrams':[[list(a),n] for a,n in sequences[k].most_common(15)]} for k,v in reg.items()}
# Cohort-based construction order in source groups: existence of if before then, not a parse.
seq={}
for label,group_iter in [('GP-H',C.defaultdict(list)),('GP-P',groups)]:
 if label=='GP-H':
  for w in words.values():group_iter[w['block']].append(w)
 total=0;matches=0
 for g in group_iter.values():
  seen=False; matched=False
  for w in g:
   if w['normalized']=='if':seen=True
   if seen and w['normalized']=='then':matched=True
  total+=1;matches+=matched
 seq[label]={'source_groups':total,'if_before_then_groups':matches}
with (R/'quotation_membership.csv').open('x',newline='') as f:w=csv.writer(f);w.writerow(['word_id','prose_span_id','page','quote_cohort']);w.writerows(rows)
with (R/'register_candidates.json').open('x') as f:json.dump({'quote_cohorts':report,'source_group_order_cue':seq,'scope':'Balanced literal double quotation marks only; quoted is not necessarily dialogue; unquoted is not necessarily narration. If before then is a sequence cue, not an identified conditional.'},f,indent=2);f.write('\n')
print(json.dumps({'quote_cohorts':{k:{'words':v['words'],'cue_per_1000':v['cue_per_1000']} for k,v in report.items()},'sequence':seq},indent=2))
