#!/usr/bin/env python3
"""Offline source-preserving forensic text workflow. Candidate annotations are not ground truth."""
import argparse, collections as C, csv, hashlib, importlib.metadata as md, json, math, re, sqlite3, statistics as st
from pathlib import Path

# Precedence is intentional: a symbol or link destination cannot become ordinary words.
LEX = re.compile(r'(?P<symbol>\*\*`\{[^{}\r\n]*\}`\*\*)|(?P<anchor>\]\(#[^\r\n)]*\))|(?P<word>[A-Za-z]+(?:[\'’\-][A-Za-z]+)*[\'’]?)|(?P<number>\d+(?:\.\d+)?(?:st|nd|rd|th)?\b)|(?P<space>\s+)|(?P<punct>.)',re.S)
GROUPS={
'DET':'a an the this that these those each every either neither some any no both all another such what which whatever whichever',
'PRN':'i me myself you yourself yourselves he him himself she her herself it itself we us ourselves they them themselves who whom whoever whomever someone somebody anyone anybody everyone everybody nobody none one ones something anything everything nothing',
'POS':'my mine your yours his her hers its our ours their theirs whose',
'AUX':'am is are was were be been being have has had having do does did done doing',
'MOD':'can could may might must shall should will would ought',
'PREP':'aboard about above across after against along amid among around as at before behind below beneath beside between beyond by concerning despite down during except for from in inside into like near of off on onto out outside over past per regarding round since than through throughout till to toward towards under underneath unlike until unto up upon via with within without',
'CONJ':'and but or nor yet so for',
'SUB':'if unless though although because since while when whenever where wherever whereas whether that as once before after until lest than provided',
'NEG':'no not never neither nor nobody none nothing nowhere cannot',
'DEG':'very too more most less least quite rather enough so almost nearly just only even much somewhat hardly barely really',
'INT':'who whom whose what which where when why how',
'DISC':'well now so then however therefore thus hence indeed anyway anyways nevertheless nonetheless meanwhile moreover furthermore still yet actually perhaps maybe oh hey yes no ok okay',
'QNT':'all some any no none many much few fewer little less several both each every enough more most least another one two three four five six seven eight nine ten',
'DEIX':'here there this that these those now then today tomorrow yesterday',
'PART':'to up down out off in on away back over through along about around aside',
'REL':'who whom whose which that where when',
'REFL':'myself yourself yourselves himself herself itself ourselves themselves',
'INDEF':'someone somebody anyone anybody everyone everybody nobody something anything everything nothing one none',
}
GROUPS={k:set(v.split()) for k,v in GROUPS.items()}
DOMAIN=set('player storyteller prompt prompts mark marks skill skills points point knowledge transpired acquired equipped demeanor condition conditions reward effect effects return continue legendary feat'.split())
META=set('Name Class Type Make Style Description Inspection Covers Creator Size Hands Attributes Inventory Slots Maximum Damage Accuracy Modifier Damage Reduction Damage Soak Action Modifier Adaptor Slots Used'.split('|'))
META_RE=re.compile(r'^(?:Name|Class|Type|Make|Style|Description|Inspection|Covers|Creator|Size|Hands|Attributes|Inventory Slots|Maximum Damage|Accuracy Modifier|Damage Modifier|Damage Reduction|Damage Soak|Action Modifier|Adaptor Slots Used)\s{2,}\S',re.I)
LEAD=re.compile(r'^\s*\*\*`(\{[^{}]*\})`\*\*')
PAGE=re.compile(r'^#### Page (\d+)\s*$')
STOP_PROVIDERS={}
try:
 from sklearn.feature_extraction.text import ENGLISH_STOP_WORDS
 STOP_PROVIDERS['sklearn']=set(ENGLISH_STOP_WORDS)
except ImportError: pass
try:
 from spacy.lang.en.stop_words import STOP_WORDS
 STOP_PROVIDERS['spacy']=set(STOP_WORDS)
except ImportError: pass

def markers(w):
 x=w.lower(); parts=[x]; contraction='NONE'
 if x in {"can't","cannot","won't","shan't","ain't"}:
  parts={'can\'t':['can','not'],'cannot':['can','not'],"won't":['will','not'],"shan't":['shall','not'],"ain't":['not']}[x]; contraction='NEGATIVE_CANDIDATE'
 elif x.endswith("n't"): parts=[x[:-3],'not']; contraction='NEGATIVE_CANDIDATE'
 elif re.fullmatch(r"(?:i|you|he|she|it|we|they|that|there|who|what|where|how|when)\'(?:m|re|ve|ll|d|s)",x):
  base,suffix=x.split("'"); parts=[base]+{'m':['am'],'re':['are'],'ve':['have'],'ll':['will'],'d':['had','would'],'s':['is','has']}[suffix];contraction='AUXILIARY_CANDIDATE'
 elif x.endswith("'s") or x.endswith("s'"): contraction='POSSESSIVE_OR_OTHER_UNRESOLVED'
 elif "'" in x: contraction='INTERNAL_APOSTROPHE_UNRESOLVED'
 tags=sorted('SW.'+k for k,v in GROUPS.items() if any(p in v for p in parts))
 hits=sorted(k for k,v in STOP_PROVIDERS.items() if x in v)
 return '|'.join(tags) or 'SW.NONE','|'.join(hits) or 'NONE',contraction,int(x in DOMAIN)

def classify(line,page,toc,prev):
 t=line.strip(); lead=LEAD.match(line); sym=lead[1] if lead else ''
 if not t:return 'blank'
 if PAGE.fullmatch(t) or t=='---':return 'layout'
 if toc and t.startswith('- '):return 'toc'
 if t.startswith('#'):return 'heading'
 if page<23:return 'frontmatter'
 if t.startswith('- '):return 'choice_candidate'
 if sym in ('{->}','{<-}'):return 'navigation'
 if sym=='{!}':return 'instruction'
 if sym=='{"}':
  body=line[lead.end():].strip()
  if re.match(r'(?i)(prompt\b|pause\b|read\b|ask the player\b)',body):return 'presentation_directive'
  if body.startswith('"'):return 'quoted_presentation_candidate'
  return 'presentation_candidate'
 if META_RE.match(t):return 'item_metadata_candidate'
 if sym:return 'mechanics_candidate'
 if prev not in ('blank','layout','heading','frontmatter','toc'):return prev
 return 'unresolved_body'

def csvout(p,fields,rows):
 with p.open('w',encoding='utf-8',newline='') as f:
  w=csv.writer(f);w.writerow(fields);w.writerows(rows)
def dump(p,obj):p.write_text(json.dumps(obj,indent=2,ensure_ascii=True,allow_nan=False)+'\n',encoding='utf-8')
def freq(c,n=30):return [[k,v] for k,v in c.most_common(n)]
def q(v,p):
 if not v:return 'UNRESOLVED'
 return round(sorted(v)[round((len(v)-1)*p)],4)
def diversity(words,c):
 n=len(words)
 if not n:return {'mtld':'UNRESOLVED','hdd':'UNRESOLVED','hdd_sample':0}
 def mtld(seq):
  seen=set(); length=0; factors=0.0
  for w in seq:
   seen.add(w); length+=1
   if len(seen)/length<=.72: factors+=1;seen.clear();length=0
  if length:factors+=(1-len(seen)/length)/(1-.72)
  return len(seq)/factors if factors else None
 f=mtld(words);r=mtld(words[::-1]); m=min(42,n); den=math.comb(n,m)
 h=sum(1-(math.comb(n-v,m)/den if n-v>=m else 0) for v in c.values())/m
 return {'mtld':round((f+r)/2,6) if f is not None and r is not None else 'UNRESOLVED','hdd':round(h,6),'hdd_sample':m}
def stats(words):
 n=len(words); c=C.Counter(words); window=min(100,n)
 if n:
  cc=C.Counter(words[:window]); total=len(cc)/window
  for i in range(window,n):
   old=words[i-window];cc[old]-=1
   if not cc[old]:del cc[old]
   cc[words[i]]+=1;total+=len(cc)/window
  mattr=total/(n-window+1)
 else:mattr=0
 return {'tokens':n,'types':len(c),'hapax':sum(v==1 for v in c.values()),'dis_legomena':sum(v==2 for v in c.values()),'ttr':round(len(c)/n,6) if n else 0,'mattr_window':window,'mattr':round(mattr,6),'entropy_bits':round(-sum(v/n*math.log2(v/n) for v in c.values()),6) if n else 0,'yules_k':round(10000*(sum(v*v for v in c.values())-n)/(n*n),6) if n else 0,'top_words':freq(c),**diversity(words,c)}

def run(source,out):
 out.mkdir(parents=True,exist_ok=True); b=source.read_bytes(); s=b.decode('utf-8'); dbpath=out/'corpus.sqlite';
 if dbpath.exists():raise FileExistsError(dbpath)
 db=sqlite3.connect(dbpath); db.executescript('''CREATE TABLE segment(id INTEGER PRIMARY KEY,line INTEGER,page INTEGER,section TEXT,block INTEGER,stream TEXT,kind TEXT,start_char INTEGER,end_char INTEGER,start_byte INTEGER,end_byte INTEGER,raw TEXT); CREATE TABLE word(id INTEGER PRIMARY KEY,segment_id INTEGER UNIQUE,line INTEGER,page INTEGER,section TEXT,block INTEGER,stream TEXT,surface TEXT,normalized TEXT,markers TEXT,stop_lists TEXT,contraction TEXT,domain_candidate INTEGER,prev_id INTEGER,next_id INTEGER,prev_markers TEXT,next_markers TEXT,FOREIGN KEY(segment_id) REFERENCES segment(id)); CREATE TABLE grammar(word_id INTEGER PRIMARY KEY,pos TEXT,chunk TEXT,pp TEXT,relation_candidate TEXT,method TEXT); CREATE TABLE rhythm(word_id INTEGER PRIMARY KEY,stress_variants TEXT,syllable_min INTEGER,syllable_max INTEGER,status TEXT);''')
 segments=[]; words=[]; lines=[]; groups=C.defaultdict(list); syms=C.Counter(); anchors=C.Counter(); stream_words=C.defaultdict(list); word_stats=C.defaultdict(C.Counter); word_pages=C.defaultdict(set); stream_lines=C.Counter(); offset=0; boff=0; page=0; section='FRONTMATTER'; toc=False; prev='blank'; block=0; sid=0; wid=0; blocks=C.defaultdict(list)
 for ln,line in enumerate(s.splitlines(keepends=True),1):
  text=line.rstrip('\r\n'); stripped=text.strip(); pm=PAGE.fullmatch(stripped)
  if pm:page=int(pm[1])
  if stripped=='## CONTENTS':toc=True
  if page>=23:toc=False
  stream=classify(text,page,toc,prev); stream_lines[stream]+=1
  if stream=='heading':section=stripped.lstrip('#').strip()
  lead=LEAD.match(text)
  if not lead and stream=='unresolved_body' and prev=='layout':pass
  # Do not reset on page markers: physical layout is not linguistic segmentation, but uncertain continuation is kept unresolved.
  if stream not in ('blank','layout') and (prev in ('blank','layout') or stream!=prev or lead or stream in ('choice_candidate','heading','toc','item_metadata_candidate')):block+=1
  if stream in ('blank','layout'):block+=1
  arrow=False; quoted=False; condition_depth=0; line_byte=boff
  for m in LEX.finditer(line):
   raw=m[0];kind=m.lastgroup;sub=stream
   if kind=='symbol':
    syms[raw[3:-3]]+=1
    if raw=='**`{->}`**':arrow=True
   elif kind=='anchor':anchors[raw[2:-1]]+=1
   if stream not in ('toc','heading','layout','frontmatter') and arrow and kind!='symbol':sub='navigation_tail'
   if kind=='punct' and raw=='"' and not arrow and stream in ('presentation_candidate','quoted_presentation_candidate','instruction','unresolved_body','choice_candidate'):
    quoted=not quoted
   if quoted and not arrow and kind in ('word','punct','number','space'):sub='quoted_span_candidate'
   if kind=='anchor':sub='machine_anchor'
   if kind=='symbol':sub='symbol'
   sid+=1; endbyte=line_byte+len(raw.encode('utf-8'));segments.append((sid,ln,page,section,block,sub,kind,offset+m.start(),offset+m.end(),line_byte,endbyte,raw));line_byte=endbyte
   if kind=='word':
    wid+=1; norm=raw.lower(); mk,sl,ct,dom=markers(raw); row=[wid,sid,ln,page,section,block,sub,raw,norm,mk,sl,ct,dom,0,0,'BOUNDARY','BOUNDARY']; words.append(row);groups[(block,sub)].append(row);stream_words[sub].append(norm);word_stats[norm][sub]+=1;word_pages[norm].add(page);blocks[block].append(row)
  offset+=len(line);boff+=len(line.encode('utf-8'));prev=stream
 # Neighbor relationships stop at stream and block boundaries; no fabricated syntactic relation.
 groups=C.defaultdict(list)
 run_id=0; last_key=None
 for r in words:
  key=(r[5],r[6])
  if key!=last_key:run_id+=1;last_key=key
  groups[(r[5],r[6],run_id)].append(r)
 for rows in groups.values():
  for i,r in enumerate(rows):
   if i:r[13]=rows[i-1][0];r[15]=rows[i-1][9]
   if i+1<len(rows):r[14]=rows[i+1][0];r[16]=rows[i+1][9]
 db.executemany('INSERT INTO segment VALUES (?,?,?,?,?,?,?,?,?,?,?,?)',segments);db.executemany('INSERT INTO word VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)',words)
 db.executescript('CREATE INDEX word_normalized ON word(normalized); CREATE INDEX word_stream ON word(stream); CREATE INDEX word_page ON word(page); CREATE INDEX seg_block ON segment(block);')
 fields='id segment_id line page section block stream surface normalized markers stop_lists contraction domain_candidate prev_id next_id prev_markers next_markers'.split()
 csvout(out/'occurrences.csv',fields,words)
 forms=C.defaultdict(C.Counter)
 for r in words:forms[r[8]][r[7]]+=1
 csvout(out/'compendium.csv',['normalized','count','surface_forms_json','candidate_markers','stop_list_membership','contraction','domain_candidate','page_count','stream_counts_json'],((w,sum(c.values()),json.dumps(dict(forms[w]),sort_keys=True),*markers(w),len(word_pages[w]),json.dumps(dict(c),sort_keys=True)) for w,c in sorted(word_stats.items())))
 csvout(out/'symbols.csv',['symbol','count'],syms.most_common());csvout(out/'anchors.csv',['destination','count'],anchors.most_common())
 # Candidate grammar with exact source-token alignment; punctuation retained for chunks. No dependency model available.
 gram=[]; grammar_error=[]; poscounts=C.defaultdict(C.Counter); chunkcounts=C.defaultdict(C.Counter); posgrams=C.defaultdict(C.Counter)
 try:
  from textblob.en import parser
  for (bl,stream,run_id),rows in groups.items():
   if stream in ('layout','frontmatter','toc','heading','navigation','navigation_tail'):continue
   # Retain punctuation located between lexical occurrences of the same block/stream.
   ids={r[1]:r[0] for r in rows}; seq=[(z[0],z[-1]) for z in segments[rows[0][1]-1:rows[-1][1]] if z[0] in ids or (z[6]=='punct' and z[5]==stream and z[-1] in ',.!?;:')]
   try:
    parsed=parser.parse([[x[1] for x in seq]],tokenize=False,relations=False,lemmata=False,collapse=False)[0]
    if len(parsed)!=len(seq) or any(a[1]!=p[0] for a,p in zip(seq,parsed)):raise ValueError('alignment')
    tags=[]
    for (i,_),p in zip(seq,parsed):
     if i in ids:
      gram.append((ids[i],p[1],p[2],p[3],'UNRESOLVED','textblob.en candidate'));poscounts[stream][p[1]]+=1;chunkcounts[stream][p[2]]+=1;tags.append(p[1])
    posgrams[stream].update(' '.join(tags[j:j+3]) for j in range(len(tags)-2))
   except Exception as e:grammar_error.append([bl,stream,str(e)])
 except ImportError:grammar_error.append(['ALL','ALL','textblob unavailable'])
 db.executemany('INSERT INTO grammar VALUES (?,?,?,?,?,?)',gram)
 csvout(out/'grammar_candidates.csv',['word_id','pos','chunk','preposition_chunk','relation_candidate','method'],gram)
 # CMU lexical stress variants; no guessed syllables for fictional terms or unresolved forms.
 rhythm=[]; pronunciation={}; stresscounts=C.defaultdict(C.Counter)
 try:
  import cmudict
  d=cmudict.dict()
  for w in word_stats:
   variants=sorted(set(''.join(c[-1] for c in ph if c[-1].isdigit()) for ph in d.get(w,[]) if any(c[-1].isdigit() for c in ph)))
   pronunciation[w]=variants
 except ImportError:pass
 for r in words:
  v=pronunciation.get(r[8],[]); status='DICT_SINGLE_STRESS' if len(v)==1 else 'DICT_MULTIPLE_STRESS' if v else 'UNRESOLVED'
  rhythm.append((r[0],'|'.join(v) or 'UNRESOLVED',min(map(len,v)) if v else -1,max(map(len,v)) if v else -1,status));stresscounts[r[6]][status]+=1
 db.executemany('INSERT INTO rhythm VALUES (?,?,?,?,?)',rhythm)
 csvout(out/'pronunciation_types.csv',['normalized','stress_variants','status','count'],((w,'|'.join(pronunciation.get(w,[])) or 'UNRESOLVED','DICTIONARY' if pronunciation.get(w) else 'UNRESOLVED',sum(c.values())) for w,c in sorted(word_stats.items())))
 # Descriptive cadence on contiguous block/stream groups; sentence boundaries are punctuation candidates.
 cadence=[]; punctuation=C.defaultdict(C.Counter); ngrams=C.defaultdict(C.Counter); funcgrams=C.defaultdict(C.Counter); edges=C.Counter(); chargrams=C.defaultdict(C.Counter); lengths=C.defaultdict(list); sentence_lengths=C.defaultdict(list); phrase_lengths=C.defaultdict(list); onset=C.defaultdict(C.Counter); ending=C.defaultdict(C.Counter); meter=C.defaultdict(C.Counter)
 for z in segments:
  if z[6]=='punct':punctuation[z[5]][z[-1]]+=1
 for (bl,stream,run_id),rows in groups.items():
  ww=[r[8] for r in rows]; lengths[stream].append(len(ww));ng=ngrams[stream];ng.update(' '.join(ww[j:j+2]) for j in range(len(ww)-1));ng.update(' '.join(ww[j:j+3]) for j in range(len(ww)-2)); mm=[r[9] for r in rows];funcgrams[stream].update(' > '.join(mm[j:j+2]) for j in range(len(mm)-1));edges.update((stream,ww[j],ww[j+1],mm[j],mm[j+1]) for j in range(len(ww)-1) if mm[j]!='SW.NONE' or mm[j+1]!='SW.NONE')
  for w in ww:chargrams[stream].update(w[j:j+3] for j in range(len(w)-2))
  # Boundary candidates limited to actual punctuation inside this stream run.
  ids={r[1]:r for r in rows}; sent=[]; phrase=0
  def close():
   if sent:
    sentence_lengths[stream].append(len(sent));onset[stream][sent[0][8]]+=1;ending[stream][sent[-1][8]]+=1
    vs=[pronunciation.get(r[8],[]) for r in sent]; unique=all(len(v)==1 for v in vs); pattern=''.join(v[0] for v in vs) if unique else 'UNRESOLVED';
    if unique and len(pattern)>=6:
     binary=''.join('0' if c=='0' else '1' for c in pattern); scores={k:round(sum(a==p[i%len(p)] for i,a in enumerate(binary))/len(binary),6) for k,p in {'iamb':'01','trochee':'10','anapest':'001','dactyl':'100'}.items()};meter[stream]['eligible_sequences']+=1
     for k,v in scores.items():meter[stream][k+'_exact']+=int(v==1)
    else:scores={}
    cadence.append([bl,stream,sent[0][0],sent[-1][0],len(sent),pattern,json.dumps(scores,sort_keys=True)])
  # Include trailing punctuation before the next word even when the last word ends this group.
  end=rows[-1][1]
  while end<len(segments) and segments[end][4]==bl and segments[end][5]==stream and segments[end][6] in ('punct','space'):end+=1
  for z in segments[rows[0][1]-1:end]:
   if z[0] in ids:sent.append(ids[z[0]]);phrase+=1
   elif z[6]=='punct' and z[5]==stream:
    if z[-1] in ',;:.!?':
     if phrase:phrase_lengths[stream].append(phrase);phrase=0
    if z[-1] in '.!?':close();sent=[]
  if phrase:phrase_lengths[stream].append(phrase)
  close()
 csvout(out/'cadence_candidates.csv',['block','stream','first_word_id','last_word_id','words','dictionary_stress_if_unique','meter_pattern_agreement_json'],cadence)
 csvout(out/'stop_relations.csv',['stream','left','right','left_markers','right_markers','count'],((*k,v) for k,v in sorted(edges.items())))
 csvout(out/'ngrams.csv',['stream','ngram','count'],((stream,k,v) for stream,c in sorted(ngrams.items()) for k,v in c.most_common()))
 csvout(out/'function_marker_bigrams.csv',['stream','markers','count'],((stream,k,v) for stream,c in sorted(funcgrams.items()) for k,v in c.most_common()))
 def dist(v):return {'n':len(v),'mean':round(st.mean(v),4) if v else 0,'median':q(v,.5),'p90':q(v,.9),'max':max(v) if v else 0}
 profile={}
 for stream,ww in sorted(stream_words.items()):
  rr=[r for r in words if r[6]==stream]; n=len(rr); counts=C.Counter(t for r in rr for t in r[9].split('|')); providers=C.Counter(t for r in rr for t in r[10].split('|') if t!='NONE');profile[stream]={**stats(ww),'candidate_marker_counts':dict(counts),'stop_list_counts':dict(providers),'any_candidate_stop_rate':round(sum(r[9]!='SW.NONE' for r in rr)/n,6),'domain_candidate_rate':round(sum(r[12] for r in rr)/n,6),'capital_initial_rate':round(sum(r[7][0].isupper() for r in rr)/n,6),'all_caps_rate':round(sum(r[7].isupper() for r in rr)/n,6),'word_length':dist([len(r[7]) for r in rr]),'block_lengths':dist(lengths[stream]),'punctuation_bounded_units':dist(sentence_lengths[stream]),'phrase_proxy_lengths':dist(phrase_lengths[stream]),'punctuation':dict(punctuation[stream]),'pos_candidate_counts':dict(poscounts[stream]),'chunk_candidate_counts':dict(chunkcounts[stream]),'top_pos_trigrams':freq(posgrams[stream]),'top_word_ngrams':freq(ngrams[stream]),'top_character_within_word_trigrams':freq(chargrams[stream]),'top_function_marker_bigrams':freq(funcgrams[stream]),'top_unit_openings':freq(onset[stream]),'top_unit_endings':freq(ending[stream]),'dictionary_stress_coverage':dict(stresscounts[stream]),'meter_candidate_counts':dict(meter[stream])}
 page_words=C.defaultdict(list)
 for r in words:page_words[(r[3],r[6])].append(r)
 csvout(out/'page_stream_statistics.csv',['page','stream','tokens','types','candidate_stop_tokens','domain_tokens','mean_word_length'],((p,st,len(rr),len({r[8] for r in rr}),sum(r[9]!='SW.NONE' for r in rr),sum(r[12] for r in rr),round(sum(len(r[7]) for r in rr)/len(rr),6)) for (p,st),rr in sorted(page_words.items())))
 windows=[]
 for stream,ww in stream_words.items():
  for i in range(0,len(ww),1000):
   chunk=ww[i:i+1000];cc=C.Counter(chunk)
   windows.append([stream,i+1,i+len(chunk),len(chunk),len(cc),round(len(cc)/len(chunk),6),sum(markers(w)[0]!='SW.NONE' for w in chunk)/len(chunk)])
 csvout(out/'stream_windows.csv',['stream','start_stream_word','end_stream_word','tokens','types','ttr','candidate_stop_rate'],windows)
 db.commit();rec=''.join(r[0] for r in db.execute('SELECT raw FROM segment ORDER BY id')).encode('utf-8'); checks={'byte_exact_reconstruction':rec==b,'all_segment_coordinates_contiguous':all(z[7]==(segments[i-1][8] if i else 0) and z[9]==(segments[i-1][10] if i else 0) for i,z in enumerate(segments)),'all_word_source_slices_match':all(s[segments[r[1]-1][7]:segments[r[1]-1][8]]==r[7] for r in words),'all_lexical_segments_covered':sum(z[6]=='word' for z in segments)==len(words),'all_words_have_markers':all(bool(r[9]) and bool(r[10]) for r in words),'frequency_conservation':sum(sum(c.values()) for c in word_stats.values())==len(words),'neighbor_reciprocity':all((not r[13] or words[r[13]-1][14]==r[0]) and (not r[14] or words[r[14]-1][13]==r[0]) for r in words),'grammar_ids_unique':len({r[0] for r in gram})==len(gram), 'grammar_eligible_coverage':len(gram)==sum(r[6] not in ('layout','frontmatter','toc','heading','navigation','navigation_tail') for r in words),'rhythm_coverage':len(rhythm)==len(words),'sqlite_integrity':db.execute('PRAGMA integrity_check').fetchone()[0]=='ok','source_unchanged':source.read_bytes()==b}
 db.close();assert all(v for k,v in checks.items() if k!='grammar_eligible_coverage'),checks
 versions={}
 for p in ['scikit-learn','spacy','textblob','cmudict']:
  try:versions[p]=md.version(p)
  except md.PackageNotFoundError:versions[p]='UNAVAILABLE'
 fingerprint={'schema':'forensic-textual-reconstruction/0.1.0-candidate','source':{'name':source.name,'sha256':hashlib.sha256(b).hexdigest(),'bytes':len(b),'physical_lines':len(s.splitlines()),'nonblank_lines':sum(bool(l.strip()) for l in s.splitlines()),'page_markers':sum(bool(PAGE.fullmatch(l.strip())) for l in s.splitlines())},'coverage':{'segments':len(segments),'words':len(words),'types':len(word_stats),'symbols':sum(syms.values()),'symbol_types':len(syms),'anchors':sum(anchors.values()),'anchor_types':len(anchors),'numbers':sum(z[6]=='number' for z in segments),'grammar_candidate_words':len(gram),'grammar_errors':grammar_error,'pronunciation_resolved_tokens':sum(r[4]!='UNRESOLVED' for r in rhythm),'stop_marker_tokens':sum(r[9]!='SW.NONE' for r in words),'stop_marker_types':sum(markers(w)[0]!='SW.NONE' for w in word_stats),'line_stream_counts':dict(stream_lines)},'whole_lexical_surface':stats([r[8] for r in words]),'streams':profile,'validation':checks,'method_versions':versions,'unresolved':['Contextual grammar and dependency parsing','Human-validated register boundaries and quote spans','Lemmatization (local TextBlob lemmatizer failed smoke test)','Cross-page and mixed-stream sentence continuity','Prosodic performance and fictional pronunciations','Author attribution requires independent corpora'],'rules':{'coordinates':'zero-based half-open byte/character spans; line/page one-based; word neighbor IDs 0 indicate boundary','tokenization':'ASCII alphabetic words with internal hyphen/apostrophe and optional final apostrophe; nonword segments are retained','stream_assignment':'heuristic line and inline candidates, not canonical semantic parse','stop_markers':'overlapping curated lexical candidates; provider membership uses exact lowercased surface','cadence':'punctuation-bounded units within block and stream, including incomplete fragments','meter':'dictionary stress patterns only, not prose scansion; secondary stress grouped with primary for template comparisons'}}
 dump(out/'fingerprint.json',fingerprint);dump(out/'validation.json',checks);dump(out/'stop_marker_registry.json',{'groups':{k:sorted(v) for k,v in GROUPS.items()},'domain_candidates':sorted(DOMAIN),'provider_lists':{k:sorted(v) for k,v in STOP_PROVIDERS.items()},'versions':versions});print(json.dumps({'source':fingerprint['source'],'coverage':fingerprint['coverage'],'checks':checks},indent=2))
if __name__=='__main__':
 p=argparse.ArgumentParser();p.add_argument('source',type=Path);p.add_argument('output',type=Path);a=p.parse_args();run(a.source,a.output)
