#!/usr/bin/env python3
"""Exact surface constructions and heuristic grammar candidates; no inferred dependencies."""
import csv,json,sqlite3,argparse,re,collections
from pathlib import Path
PATTERNS={
 'if_then_ordered': r'\bif\b.{0,220}?\bthen\b',
 'unless_clause_marker':r'\bunless\b',
 'else_then':r'\belse then\b',
 'has_transpired':r'\b(?:has|have|had) (?:not )?transpired\b',
 'you_are':r'\byou are\b',
 'you_can':r'\byou can\b',
 'you_have':r'\byou have\b',
 'you_see':r'\byou see\b',
 'you_hear':r'\byou hear\b',
 'do_you':r'\bdo you\b',
 'do_not':r'\bdo not\b',
 'there_be':r'\bthere (?:is|are|was|were)\b',
 'modal_be':r'\b(?:can|could|may|might|must|shall|should|will|would) be\b',
 'prompt_with_following_questions':r'\bprompt with the following questions\b',
 'you_want_to':r'\byou want to\b',
 'in_order_to':r'\bin order to\b',
 'as_if':r'\bas if\b',
 'not_only':r'\bnot only\b',
 'would_have':r'\bwould have\b',
 'has_been':r'\b(?:has|have|had) been\b',
}
def run(results):
 db=sqlite3.connect((results/'corpus.sqlite').resolve().as_uri()+'?mode=ro',uri=True); counts=collections.Counter(); n=collections.Counter(); matches=[]; runs=[];run=[]
 for row in db.execute('SELECT id,stream,normalized,prev_id,page FROM word ORDER BY id'):
  n[row[1]]+=1
  if row[3]==0 and run:runs.append(run);run=[]
  run.append(row)
 if run:runs.append(run)
 for run in runs:
  s=' '.join(x[2] for x in run); starts=[];pos=0
  for x in run:starts.append(pos);pos+=len(x[2])+1
  for name,p in PATTERNS.items():
   for m in re.finditer(p,s):
    import bisect
    i=bisect.bisect_right(starts,m.start())-1;j=bisect.bisect_left(starts,m.end())-1
    counts[(run[0][1],name)]+=1;matches.append([name,run[0][1],run[i][0],run[j][0],run[i][4],m[0]])
 with (results/'construction_occurrences.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['candidate','stream','first_word_id','last_word_id','page','normalized_span']);w.writerows(matches)
 with (results/'construction_profile.csv').open('w',newline='',encoding='utf-8') as f:
  w=csv.writer(f);w.writerow(['stream','candidate','count','per_1000_words']);w.writerows((s,k,counts[(s,k)],round(counts[(s,k)]*1000/n[s],6)) for s in sorted(n) for k in PATTERNS)
 fp=json.loads((results/'fingerprint.json').read_text());fp['construction_candidates']={'method':'surface patterns within contiguous stream runs; not syntactic parse; punctuation removed, no cross-run matching','patterns':PATTERNS,'counts_by_stream':{s:{k:counts[(s,k)] for k in PATTERNS} for s in sorted(n)}};(results/'fingerprint.json').write_text(json.dumps(fp,indent=2)+'\n');db.close()
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('results',type=Path);run(p.parse_args().results)
